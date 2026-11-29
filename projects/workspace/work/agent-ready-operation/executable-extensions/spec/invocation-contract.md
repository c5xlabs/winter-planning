# Invocation contract

What the binary gives every external program it runs — argument vector, working directory, standard input, environment —
and what it reads back. One row per seam; an extension author relies on nothing outside its row. Reference locations are
paths under `tools/winter-cli/src/winter_cli/` of the `winter-workspace` repository at `b57b020`. The declarations that
name these programs are the [extension manifest](../../extension-management/spec/extension-manifest.md) and the
[configuration model](../../../../delivered/parallel-workspaces/workspace-configuration/spec/configuration-model.md).
Service providers are part of the binary, not a seam (`decision:builtin-service-providers`), and provision handlers are
declared by the workspace alone and started as
[provision-declarations.md](../../../running-environments/resource-provisioning/spec/provision-declarations.md), Launch,
gives (`decision:workspace-provision-handlers`).

This is a contract toward other programs, so argument vectors, working directories, environment variable names and
values, and the two line protocols are fixed exactly. Texts the binary writes about a child — a failure message, a
result's `message` it composes itself — are its own wording (`decision:functional-parity`).

## Domain

Variable groups. Every child starts from a copy of the binary's own environment, as
[reconciliation.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/reconciliation.md), Commands,
environment, gives the setup commands: `WINTER_LAUNCH_TIME` left out (`cli.py:365-372`) and `GIT_SSH_COMMAND` set to the
keepalive default when absent (`cli.py:423`, `core/ssh_keepalives.py:25`); a group adds to or overwrites it.

| Group          | Variables                                                                                                       | Values                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| -------------- | --------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Base five      | `WINTER_WORKSPACE_DIR`, `WINTER_EXT_DIR`, `WINTER_EXT_PREFIX`, `WINTER_EXT_CONFIG_DIR`, `WINTER_SERVICE_PREFIX` | Workspace root; the extension's source (a standalone's clone, a project extension's source checkout); resolved prefix; the entry's `config_dir`, else `.winter/config/<name>`, joined to the root and resolved as reconciliation.md's `resolve`, a missing component kept as text, never canonicalized; the `service_prefix` key. Absolute paths. (`core/extension_invocation.py:16-50`, `modules/workspace/repository_factory.py:115,198`) |
| Scope trio     | `WINTER_ENV`, `WINTER_ENV_INDEX`, `WINTER_PORT_BASE`                                                            | Env name; its index, as the caller supplies it ([lifecycle-hooks.md](./lifecycle-hooks.md), Domain); `port_base(index)`. Decimal strings.                                                                                                                                                                                                                                                                                                   |
| Workspace port | `WINTER_WORKSPACE_PORT_BASE`                                                                                    | `port_base(0)`.                                                                                                                                                                                                                                                                                                                                                                                                                             |
| Lint           | `WINTER_CLI`, `WINTER_LINT_SCOPE`, `WINTER_LINT_PATHS`                                                          | The binary's own resolved executable path; `all`, `repo`, `env`, or `changed`; newline-joined absolute paths.                                                                                                                                                                                                                                                                                                                               |
| Tracing        | `TRACEPARENT`, `TRACESTATE`                                                                                     | Hook, probe, lint, and setup rows: with tracing on and a span context active, sampled or not, `TRACEPARENT` is overwritten and `TRACESTATE` set from that context or removed; otherwise the inherited values pass through (`core/internal/local_subprocess_runner.py:200-218`, `core/internal/otel_command_tracer.py:324-345`). An env band command entry gets no injection. Never passed to a launched service.                            |

No row here sets the scope trio for the workspace scope: a workspace-scope hook, probe, or lint check gets none of its
own and inherits whatever values the caller's environment holds (`modules/workspace/extension_hook_service.py:237-242`).
Each seam identifies its context to the child by these signals (`product:controlled-execution`):

| Item                    | Hook                                                                                                                   | Extension probe or lint check                       | Workspace probe or lint check |
| ----------------------- | ---------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------- | ----------------------------- |
| Workspace               | `WINTER_WORKSPACE_DIR`                                                                                                 | same                                                | same                          |
| Extension               | `WINTER_EXT_DIR`, `WINTER_EXT_PREFIX`                                                                                  | same                                                | none: the workspace's own     |
| Scope                   | the scope trio and cwd for an env hook; none of its own for the workspace hook, which inherits an ambient `WINTER_ENV` | none of its own; a lint check's `WINTER_LINT_SCOPE` | same                          |
| Writable asset location | `WINTER_EXT_CONFIG_DIR`, a path that may not exist yet                                                                 | same                                                | none                          |

Interaction is not signalled: the child is given the stdin and the `GIT_TERMINAL_PROMPT` of Seams, and the binary
follows the interaction line of Execution policy. The `WINTER_ENV=workspace` scope of provisioning is the
[resource-provisioning](../../../running-environments/resource-provisioning/spec/provision-declarations.md) Launch
environment's.

## Interfaces

### Seams

Standard input and the git prompt switch, for every row of the table below:

```text
# reference: container.py:145-177,213-215; core/internal/local_subprocess_runner.py:193-218;
#            modules/workspace/internal/subprocess_command_entry_runner.py:147
stdin                 inherited from the binary, so a child can read the terminal the binary was started on
                      closed (/dev/null) in two cases only:
                          an env band command entry, always
                          every child of an init run the dashboard starts in-process
GIT_TERMINAL_PROMPT   not set by the binary; a value already in its environment is inherited unchanged
                      set to 0 in one case only:
                          every child of an init run the dashboard starts in-process, the git calls of that
                          run, clone included, among them
```

A hook, probe, lint check, setup command, or git call started by an ordinary command therefore inherits standard input
and receives no `GIT_TERMINAL_PROMPT` from the binary.

| Seam                                 | Declared by                   | argv                                                  | cwd                      | Environment                                                                                                 | Read back                                                        |
| ------------------------------------ | ----------------------------- | ----------------------------------------------------- | ------------------------ | ----------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------- |
| Hook `on_env_init`, `on_env_destroy` | manifest `[hooks]`            | the resolved script path alone                        | `<root>/<env>`           | base five, workspace port, scope trio                                                                       | merged stream, by line; exit code                                |
| Hook `on_workspace_reconcile`        | manifest `[hooks]`            | the resolved script path alone                        | workspace root           | base five, workspace port                                                                                   | same                                                             |
| Extension doctor probe               | manifest `doctor`             | the resolved script path alone                        | workspace root           | base five                                                                                                   | captured: stdout as probe NDJSON, stderr separately; exit code   |
| Workspace doctor probe               | workspace key `doctor`        | the resolved script path alone                        | workspace root           | `WINTER_WORKSPACE_DIR` only                                                                                 | same; source label `project`                                     |
| Extension lint check                 | manifest `lint`               | the resolved script path alone                        | workspace root           | base five, lint                                                                                             | captured: stdout as finding NDJSON, stderr separately; exit code |
| Workspace lint check                 | workspace key `lint`          | the resolved script path alone                        | workspace root           | `WINTER_WORKSPACE_DIR`, lint                                                                                | same                                                             |
| Repository setup command             | repository entry `cmd`        | `/bin/sh -c <command>`                                | the checkout or worktree | the quiet set below; for a `nested = true` project, added to `scrubbed` of the nested invocation leaf below | merged stream, by line; exit code                                |
| Env band command entry               | `env.*.vars.<KEY>` table      | shell-split argv, or `/bin/sh -c` when `shell = true` | workspace root           | as value-lookups.md, The child, gives                                                                       | captured: stdout parsed by `format`; stderr separately           |
| Nested workspace                     | project entry `nested = true` | the nested invocation leaf below                      | the nested root          | the nested invocation leaf below                                                                            | the nested invocation leaf below                                 |

Read-back modes (`core/internal/local_subprocess_runner.py:304-340`):

```text
merged stream   the child's stderr is redirected into its stdout; the binary reads one stream line by line as it
                is produced, so stderr lines and stdout lines arrive interleaved in the order the child wrote them
                each line becomes one `cmd_output_line` event; nothing distinguishes a stderr line from a stdout line
                read through the program port's `stream`, split at "\n" and decoded with invalid bytes replaced, as
                reconciliation.md, Commands, stdout, gives the setup commands (decision:functional-parity)
                # hooks: modules/workspace/extension_hook_service.py:247; setup commands: init_service.py:928
captured        stdout and stderr are collected separately and read after the child exits, each decoded as UTF-8
                with invalid bytes replaced (core/internal/local_subprocess_runner.py:228-252)
reconciliation.md = ../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/reconciliation.md
```

Quiet set, added for repository setup commands (`modules/workspace/init_service.py:42-53,924`): `CI=1`, `TERM=dumb`,
`NO_COLOR=1`, `FORCE_COLOR=0`, `NPM_CONFIG_PROGRESS=false`, `PNPM_PROGRESS=false`, `PYTHONUNBUFFERED=1`,
`PIP_PROGRESS_BAR=off`, `DOTNET_NOLOGO=1`, `DOTNET_CLI_TELEMETRY_OPTOUT=1`.

value-lookups.md is [the scope-environment leaf](../../../running-environments/scope-environment/spec/value-lookups.md)
of `epic:running-environments/scope-environment`, which owns the command entry's child, deadline, and kill. The nested
workspace's program, environment, and read-back, and the scrubbed environment a `nested = true` project's setup command
starts from, are owned by the nested invocation leaf,
[invocation.md](../../../../delivered/parallel-workspaces/nested-workspaces/spec/invocation.md), of
`epic:parallel-workspaces/nested-workspaces`; every other setup command starts from the binary's environment unchanged.

### Commands that start a seam

```text
# product:read-without-execution, engineering:external-participation
ws init (bare, --all)    repository setup commands, nested workspaces, on_workspace_reconcile
ws init <env>, --all     repository setup commands, nested workspaces, on_env_init
ws destroy               nested teardown, on_env_destroy
winter doctor            extension and workspace doctor probes
winter lint              extension and workspace lint checks
an env band lookup       command entries, for the commands value-lookups.md's consumers.md lists
every other command      starts no seam: reading a manifest, rendering AGENTS.winter.md, projecting skills and agents,
                         `winter agents`, `ws status`, `ws prune`, and help read declarations and run none of them
```

No seam is loaded into the binary: every row is a separate process, and its result is read back only as the row's
read-back gives, so no host-language object or callback crosses it.

### Execution policy

```text
# engineering:process-execution, decision:agent-ready-operation/executable-extensions/execution-policy
timeout:      none for hooks, probes, lint checks, setup commands
              30 s for an env band command entry, as value-lookups.md, The child, gives
output:       unbounded; streamed, not buffered, on the merged-stream rows
interaction:  the binary answers no prompt on a child's behalf; stdin is inherited except in the two cases
              Seams names, so a child may prompt on the terminal
inheritance:  the whole parent environment, less WINTER_LAUNCH_TIME and with GIT_SSH_COMMAND defaulted, plus the
              row's groups; nothing else is removed, so a caller's WINTER_ENV,
              WINTER_ENV_INDEX, or WINTER_PORT_BASE reaches a workspace-scope hook, probe, or lint check unchanged
              (engineering:invocation-authority); value-lookups.md's `remove` list is the command entry's alone
process tree: hooks, probes, lint checks, and setup commands start in the binary's process group (Group::Inherit);
              a streamed child is waited for until the merged pipe closes and the child is reaped, a captured one
              until it is reaped; with no deadline the binary signals none of them on these paths
              a read of the merged pipe that fails after the start: the child and its direct children are killed
              with SIGKILL, the child reaped, and the hook fails with HookError::Read, never Spawn; programs.rs's `stream`
              answers the two apart, a start error before any line and a read error after; the direct
              children are listed with `ps -A -o pid= -o ppid=`, filtered on the child's pid, which Linux and
              macOS both accept; programs.rs's `children_of` changes from `ps --ppid`, which macOS lacks
              interrupt: the invocation ends as runtime.md, Interrupts and signals, gives, the
              aborted notice then _exit(1), without waiting; the terminal's SIGINT reaches the children in the
              foreground process group with the binary, and a descendant that ignores it, or is not in that group,
              survives
              an env band command entry's group and kill are value-lookups.md's
trust:        a declared script is run when it resolves inside its declaring directory, exists, and is executable
runtime.md = ../../../../delivered/parallel-workspaces/component-runtime/spec/runtime.md
```

Shell use. A script row starts `Program::Argv` with the resolved script path as its one argument, so the child's argv[0]
is that absolute path with symlinks resolved (`modules/workspace/extension_hook_service.py:213,247`,
`modules/doctor/extension_probe_service.py:70,115`, `modules/doctor/workspace_probe_service.py:38,73`,
`modules/lint/extension_lint_service.py:96,110`, `modules/lint/workspace_lint_service.py:54,66`). Two rows run a
declared command line through `/bin/sh -c`; every other row executes an argument vector directly, and no shell is
inferred from other text.

| Row                                        | Command line declared by                 |
| ------------------------------------------ | ---------------------------------------- |
| Repository setup command                   | the operator, in workspace configuration |
| Env band command entry with `shell = true` | the operator, in workspace configuration |

### Script preflight

Applies to hooks, probes, and lint checks. The declaring directory is the extension's source, or the workspace root for
workspace keys. The checks run in this order: the declared value joined to the declaring directory (an absolute value
replaces it), symlinks resolved; containment in the declaring directory, itself resolved; a regular file, following
links, so a directory or a dangling link is missing; executable by the invoking user (`access(X_OK)`).

| Condition                           | Hook                              | Probe or lint check                                                        |
| ----------------------------------- | --------------------------------- | -------------------------------------------------------------------------- |
| Path resolves outside the directory | repo error; the script is not run | one `fail` result, name `doctor` or check `lint`; the script is not run    |
| File missing                        | same                              | same                                                                       |
| File not executable                 | same                              | same, with a remediation that names the path and how to make it executable |
| Program cannot be started           | repo error `Spawn`                | as a non-zero exit whose stderr is the start error's text: one `fail`      |

An extension probe or lint check runs only for a member of `extensions` with a manifest file, not under
`adopt_extensions = "none"`; a manifest that fails to load is extension-manifest.md's one `manifest` result, whose
source is the extension's name (`modules/doctor/extension_probe_service.py:55-65`,
`modules/lint/extension_lint_service.py:62-68`). The workspace's own `doctor` and `lint` run under every mode. Every
other result's source, preflight failures included, is the extension's resolved prefix, or `project` for the workspace's
own. Lint scripts run one at a time in declared order, each checked as above: a preflight failure is that script's one
`fail`, and the later scripts still run (`modules/lint/extension_lint_service.py:88-113`). The lint checks run once per
resolved scope, each with that scope's `WINTER_LINT_SCOPE` and `WINTER_LINT_PATHS`; a `--changed` scope with no paths
starts no script (`modules/lint/handler.py:57-70`).

### Hooks

Where each hook runs, which extensions it starts, its events, and its result are
[lifecycle-hooks.md](./lifecycle-hooks.md).

```text
# product:lifecycle-contributions, decision:agent-ready-operation/executable-extensions/hook-policy
# reference: modules/workspace/extension_hook_service.py:176-256
declared:   the phase's value in the manifest's `hooks`, non-empty; absent or "" counts as success and nothing runs
order:      lifecycle-hooks.md, Dispatch: the members of `extensions` in order, one at a time
label:      "hook <phase>", the command of its CmdStarted and CmdCompleted
success:    exit 0
failure:    a repo error for the declaring repository, its cause the HookError below
```

```rust
// The typed cause of a hook's repo error.
pub enum HookError {
    Manifest(ManifestError),                                        // the manifest could not be loaded
    EscapesExtension { hook: String },                              // resolves outside the checkout; not run
    NotFound { hook: String, path: PathBuf },                       // not run
    NotExecutable { hook: String },                                 // not run
    Spawn { name: String, #[source] cause: std::io::Error },        // could not be started; the cause is the OS's
    Read { name: String, #[source] cause: std::io::Error },         // the merged pipe failed after the start; killed
    Exit { name: String, code: i32 },                               // non-zero exit; minus the signal number when killed
}
```

### Probe protocol (`doctor`)

One JSON object per stdout line.

| Field         | Type                       | Required |
| ------------- | -------------------------- | -------- |
| `name`        | string                     | yes      |
| `status`      | `pass` \| `warn` \| `fail` | yes      |
| `message`     | string                     | no       |
| `remediation` | string                     | no       |

| Input                      | Result                                                                                                                                                      |
| -------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Line that is not JSON      | `warn`, name `doctor`; the message quotes the start of the line                                                                                             |
| JSON that is not an object | `warn`, name `doctor`                                                                                                                                       |
| Object without `name`      | `warn`, name `doctor`                                                                                                                                       |
| Unknown `status`           | `warn` under the given name; the message names the status given; any value not one of the three, an array or object included (`decision:functional-parity`) |
| Non-zero exit              | one more `fail`, name `doctor`; its message is the child's stderr, stripped, or names the exit code when stderr is empty                                    |

```text
# reference: modules/doctor/probe_parser.py:9-81
lines        stdout split as Python's str.splitlines, each stripped of surrounding white space; a blank line is skipped
object       parsed as Python's json.loads parses one line; `name` must be a non-empty string
message      absent or null -> ""; any other value -> Python's str() of it
remediation  absent, null, or falsy -> none; any other value -> Python's str() of it
order        one result per line in stdout order, then the non-zero-exit result
```

### Finding protocol (`lint`)

One JSON object per stdout line.

| Field         | Type                       | Required | Note                             |
| ------------- | -------------------------- | -------- | -------------------------------- |
| `check`       | string                     | yes      | `name` is accepted in its place. |
| `status`      | `pass` \| `warn` \| `fail` | yes      |                                  |
| `message`     | string                     | no       |                                  |
| `file`        | string                     | no       |                                  |
| `line`        | integer or digit string    | no       | A boolean is ignored.            |
| `remediation` | string                     | no       |                                  |

| Input              | Result                                                                                                        |
| ------------------ | ------------------------------------------------------------------------------------------------------------- |
| Protocol violation | `warn`, check `lint`, under the same four cases as the probe protocol                                         |
| Non-zero exit      | one more `fail`, check `lint`; its message is the child's stderr, stripped, or names the exit code when empty |

```text
# reference: modules/lint/finding_parser.py:10-104; lines, object, message, remediation, and order as the probe protocol
check        `check` when truthy, else `name`; must then be a non-empty string
file         a non-empty string, else none
line         an integer that is not a boolean, or a string whose trimmed form is all digits; anything else none
```
