# Sessions and launch

The tmux provider's sessions on the shared `winter` tmux server, how a target becomes exact owned sessions and panes,
the environment every process it starts gets, and `declared` and `up`. It implements `ServiceProvider` of
[provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md) in
`crates/core/src/services/tmux.rs` (`decision:builtin-service-providers`); dispatch, fan-out, and readiness are that
spec's. Declarations are [service-declarations.md](./service-declarations.md); status and logs are
[observation-and-logs.md](./observation-and-logs.md); `down`, `restart`, and process termination are
[stop-and-recovery.md](./stop-and-recovery.md). Reference locations are paths under `src/` of the `winter-service-tmux`
repository at `30b8ce1`; `hooks/` and `workflow/` paths are from its root. Message wording is the binary's own
(`decision:functional-parity`). Every failure below is a `ProviderFailure` with exit `1` and a message naming the scope
and the cause.

## System

```text
server      one tmux server per user, addressed by every call as `tmux -L winter`; every workspace on the machine
            shares it, and nothing else of Winter's runs on the user's default server
tmux        the first executable `tmux` on the snapshot's PATH (child-processes.md, find_program), resolved once per
            action and run by that absolute path; none found -> failure "tmux not found on PATH", naming tmux as
            a prerequisite to install; Winter starts no replacement
session     one per (workspace, scope): `<prefix>-<scope>`, scope a feature env name or `workspace`
pane        one per declared service, addressed `<window>.<pane>` inside its scope's session
no links    nothing is created in an environment's root: no up, down, status, or restart entry points
            (decision:running-environments/provider-tmux/no-entry-points); the reference's on_env_init hook
            (hooks/init-worktree.sh) has no replacement
attach      a person attaches with tmux itself, `tmux -L winter attach -t '=<session>:'`; status's handle names the
            pane (product:tmux-terminal-services)
tests       no test starts tmux, pgrep, or ps, or signals a process (winter-workspace's AGENTS.md, Standing rules;
            testing.md): the provider's tests run against stubs `tmux`, `pgrep`, and `ps` in the isolated tree's
            bin/ (test-harness.md, The isolated tree) that record their argv and answer what a test gives them; the
            real tmux server is exercised by the manual method `workspace:manual-tmux` of winter-workspace's
            context/verification/matrix.md
manual      tmux places the socket under TMUX_TMPDIR, else /tmp, and never under TMPDIR, so the manual method sets
            TMUX_TMPDIR to a directory inside its scratch workspace, which keeps the developer's own `winter` server
            out of reach, and ends with `tmux -L winter kill-server` under that environment
```

test-harness.md is
[../../../../delivered/parallel-workspaces/component-runtime/spec/test-harness.md](../../../../delivered/parallel-workspaces/component-runtime/spec/test-harness.md);
testing.md is `context/standards/testing.md` of `winter-workspace`.

Files, one per flow, every one declared, present and empty, before any is filled. A file is filled by one slice, except
where later slices extend it in order (`declarations.rs`, `status.rs`) or extend it beside each other and rebase
(`up.rs`, by the dependency waits and the startup retries):

| File, under `crates/core/src/services/` | Holds                                                                                        |
| --------------------------------------- | -------------------------------------------------------------------------------------------- |
| `tmux.rs`                               | `Tmux`, the constants, and its `ServiceProvider` impl, each method one call into a flow file |
| `tmux/declarations.rs`                  | service-declarations.md's tmux items                                                         |
| `tmux/client.rs`                        | the Tmux calls, Server environment, Session name, and `Ownership`                            |
| `tmux/selection.rs`                     | Target resolution                                                                            |
| `tmux/launch.rs`                        | Base environment and scope sources, Launch preflight, Launch line                            |
| `tmux/up.rs`                            | Up, Partial up, Dependency order, Layout hook, Dependencies, Startup retries, and Retention  |
| `tmux/processes.rs`                     | the base environment `B`, and stop-and-recovery.md's Process table and Termination           |
| `tmux/stop.rs`                          | stop-and-recovery.md's Down                                                                  |
| `tmux/restart.rs`                       | stop-and-recovery.md's Restart                                                               |
| `tmux/status.rs`                        | observation-and-logs.md's Status, Health probes, Ports, and the Python dialect translation   |
| `tmux/logs.rs`                          | observation-and-logs.md's Logs                                                               |
| `tmux/doctor.rs`                        | diagnostics.md                                                                               |

Visibility, under `decision:running-environments/service-orchestration/provider-landing`: `Tmux` is `pub` and
re-exported by name from `lib.rs`, and it and its `ServiceProvider` impl land first, with `env_state` whole; until its
flow is built, an action answers `ProviderFailure { exit: 1 }` naming the action, and `doctor` answers no check. Each
flow wires its own trait method. A slice adds only the items, fields, and variants its own code reads or constructs, or
that it re-exports; the rest arrive with their first reader. An item whose first non-test reader lands in a later slice
is `pub` and re-exported by name from `lib.rs`, permanently, as `Tmux<Name>` or `tmux_<name>`, with the types of its
signature and the fields it exposes `pub` beside it. No command reaches `Tmux` until `builtin()` holds it
([provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md),
Provider set).

Programs the provider starts, each through the program port of
[child-processes.md](../../../../delivered/parallel-workspaces/repository-catalog/spec/child-processes.md) as
[value-lookups.md](../../../../delivered/running-environments/scope-environment/spec/value-lookups.md), Domain, and
[invocation.md](../../../../delivered/parallel-workspaces/nested-workspaces/spec/invocation.md) extend it:

| Program                          | Port form                      | Environment        | Leaf                    |
| -------------------------------- | ------------------------------ | ------------------ | ----------------------- |
| `tmux -L winter …`               | `Program::Argv`, absolute path | server environment | this leaf               |
| source script `/bin/sh -c …`     | `Program::Argv` `/bin/sh`      | base + scope       | this leaf               |
| layout hook                      | `Program::Argv`, absolute path | hook environment   | this leaf               |
| `winter service status … --json` | `Program::Winter`              | base               | this leaf, Dependencies |
| `pgrep -P`, `ps -o etimes=`      | `Program::Argv`                | base               | stop-and-recovery.md    |
| health `cmd` probe `/bin/sh -c`  | `Program::Argv` `/bin/sh`      | probe environment  | observation-and-logs.md |

The pane shell, the service command, `winter env`, and the capture writer run inside tmux panes, children of the tmux
server, never of the binary. The capture writer is the binary's hidden `service tmux-log-writer` command
([observation-and-logs.md](./observation-and-logs.md), Capture writer).

## Domain

```rust
// crates/core/src/services/tmux.rs — engineering:tmux-native-workflow, engineering:tmux-environment-boundary
pub struct Tmux;                                // impl ServiceProvider; Backend::Tmux

pub(crate) const SOCKET: &str = "winter";
pub(crate) const MARK_WORKSPACE: &str = "@winter-workspace";   // session user option: the canonical root
pub(crate) const MARK_SCOPE: &str = "@winter-scope";           // session user option: the scope name
pub(crate) const WIDTH: u16 = 200;                             // new-session -x
pub(crate) const HEIGHT: u16 = 50;                             // new-session -y

// tmux/client.rs, through TmuxClient below.
pub(crate) struct SessionName(String);          // "<prefix>-<scope>"
pub(crate) fn session_name(decls: &Declarations, call: &Invocation<'_, '_>, scope: &str)
    -> Result<SessionName, ProviderFailure>;

pub(crate) struct SessionRow { pub name: String, pub workspace: String, pub scope: String }   // "" when unset
pub(crate) enum Ownership {
    Absent,                          // no session of that exact name, or no server
    Owned,                           // workspace == canonical root and scope == scope
    Foreign { workspace: String },   // marked by another workspace, or another scope of this one
    Unmarked,                        // a session of that name with no workspace mark
}
pub(crate) struct Pane { pub target: String, pub pid: u32 }   // "<window_index>.<pane_index>", pane_pid

// tmux/selection.rs. What one Target or pattern list selects in a scope.
pub(crate) enum Selected { Whole, Services(Vec<String>) }      // Services: declaration order, each once

// tmux/client.rs. The tmux calls, over RunPrograms; a unit test substitutes a recording RunPrograms.
pub(crate) struct TmuxClient<'a> {
    programs: &'a dyn RunPrograms,
    tmux: PathBuf,                            // the absolute path found on the snapshot's PATH
    server_env: Vec<(OsString, OsString)>,    // Server environment, below
}

// crates/core/src/services/host.rs — ProviderHost gains, for the Launch line; every implementor gains it: the OS host
// answers process::Invocation.executable, which main.rs fills from std::env::current_exe and an in-memory invocation
// sets to the binary it names; the in-memory host of the unit tests answers the path its test set.
fn executable(&self) -> &Path;
```

## Interfaces

### Tmux calls

Every call is `<tmux> -L winter <command…>`, except doctor's default-server read `<tmux> -L default list-sessions …`;
stdin null, stdout and stderr captured, no timeout. Every target is exact and colon-terminated: a session or
session-level argument is `=<name>:`, a pane argument `=<name>:<window>.<pane>`. A bare `=<name>` is never passed, since
tmux reads a `.` in it (an env named `v1.2`, which env-names.md allows) as a pane separator and fails with "can't find
pane".

| Use               | Command                                                                                                                                                  | Result                                                                                |
| ----------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| sessions          | `list-sessions -F '#{session_name}<TAB>#{@winter-workspace}<TAB>#{@winter-scope}'`                                                                       | rows; no server -> no rows; other non-zero -> failure                                 |
| create            | `new-session -d -s <name> -c <scope root> -x 200 -y 50 ; set-option -t =<name>: @winter-workspace <root> ; set-option -t =<name>: @winter-scope <scope>` | non-zero -> failure with exit and stderr                                              |
| windows           | `list-windows -t =<name>: -F '#{window_index}'`                                                                                                          | non-empty lines; non-zero -> failure                                                  |
| panes             | `list-panes -s -t =<name>: -F '#{window_index}.#{pane_index} #{pane_pid}'`                                                                               | lines split at the first space, pid parsed; other lines skipped; non-zero -> failure  |
| send              | `send-keys -t =<name>:<w>.<p> <line> Enter`                                                                                                              | non-zero -> failure                                                                   |
| capture           | `capture-pane -t =<name>:<w>.<p> -p`                                                                                                                     | stdout; non-zero -> failure                                                           |
| hook client value | `display-message -p -t =<name>: '#{socket_path},#{pid},#{session_id}'`                                                                                   | `<socket>,<pid>,<id without $>`; not three fields at the last two "," -> failure      |
| kill              | `kill-session -t =<name>:`                                                                                                                               | exit 0 -> done; exit 1 -> sessions again, the name still listed -> failure, else done |
| doctor reads      | `-V`; `show-environment -g`; `-L default list-sessions -F '#{session_name}'`                                                                             | [diagnostics.md](./diagnostics.md)                                                    |

```text
# product:tmux-owned-recovery, engineering:tmux-process-ownership
no server     list-sessions exits non-zero with stderr beginning "no server running on ", or "error connecting to"
              ending "(No such file or directory)" or "(Connection refused)"; any other non-zero exit is a failure
              naming the socket and tmux's stderr, never an absent session
              registered deviation, decision:running-environments/provider-tmux/reference-corrections (product:service-control-outcomes, product:tmux-owned-recovery):
              the reference read any non-zero exit as no sessions (cli_tmux_repository.py:49-60)
exact names   ownership compares SessionRow.name to the session name in the binary, byte for byte; tmux resolves
              every mutating -t through "=", so `winter-a` never reaches `winter-alpha`
              registered deviation, decision:running-environments/provider-tmux/reference-corrections (product:tmux-owned-recovery): the reference's has-session,
              send-keys, list-panes, capture-pane, and kill-session pass the bare name and accept tmux's prefix
              match (service_orchestrator/modules/orchestrate/internal/cli_tmux_repository.py:39-204)
markers       written in the same tmux command as the session's creation, so a session this binary creates is never
              seen unmarked; the root is the canonicalized Invocation.root
              registered deviation, decision:running-environments/provider-tmux/recovery-identity:
              the reference marks nothing and treats any session of the name as its own
kill check    registered deviation, decision:running-environments/provider-tmux/reference-corrections (product:tmux-owned-recovery): the reference ignores
              kill-session's exit 1 (cli_tmux_repository.py:95-106); here a session still listed after it fails the stop
```

`Ownership` of a session name, from one `sessions` call:

| Row of that exact name                        | Ownership               |
| --------------------------------------------- | ----------------------- |
| none, or no server                            | `Absent`                |
| workspace = canonical root, scope = the scope | `Owned`                 |
| workspace = "" (unset)                        | `Unmarked`              |
| anything else                                 | `Foreign { workspace }` |

What each action does with each value is that action's flow; under
`decision:running-environments/provider-tmux/recovery-identity` an `Unmarked` session is never adopted: `up`, `down`,
and `restart` refuse it with guidance ([stop-and-recovery.md](./stop-and-recovery.md), Recovery).

### Session name

```text
# reference: service_orchestrator/modules/orchestrate/session_context_builder.py:178-204
prefix      Declarations.session_prefix when declared, else Invocation.service_prefix
            both absent or empty -> failure naming the two sources
name        "<prefix>-<scope>"; the workspace scope is the literal "workspace"
session_prefix is deprecated (decision:running-environments/provider-tmux/session-reconciliation): it still takes effect, and load warns
(service-declarations.md, Load faults)
```

### Target resolution

```text
# product:precise-service-selection; reference: service_orchestrator/modules/orchestrate/dispatch_service.py:46-261,
#   selector_service.py:60-217, pattern_match.py; globs are the fnmatchcase of provider-contract.md, Selection
declared of a scope    the project list for a feature scope, the workspace list for `workspace`
up, down     Target.service absent or "*"         -> Selected::Whole, whatever is declared
             Target.service a glob                 -> the declared names it matches, in declaration order
                                                      none -> failure "pattern '<scope>/<glob>' matched no services";
                                                      no tmux call is made
             up only: Services gains, transitively, every declared service of the scope a selected service's
             depends_on names locally (without "/", or with "<scope>/"), in declaration order; registered deviation, decision:running-environments/provider-tmux/session-reconciliation: the reference started only
             the matched services (orchestrator_service.py:285-287)
             Services naming every declared service of the scope is treated as Whole
status       Target.service absent counts as "*"; the matched names, as above; none -> the same failure
restart, logs (patterns, each <scope>[/<svc>], a bare one counting <svc> as "*"):
             scope "workspace"      -> the workspace scope only; matched against the workspace list
             scope a glob           -> the scopes of the Owned feature sessions of this workspace whose name is
                                       "<prefix>-<scope>", in list-sessions order, that the glob matches;
                                       never `workspace` (provider-contract.md, Fan-out and Restart routing)
             scope a literal        -> that scope
             each candidate scope: the declared names the service segment matches, appended in declaration order,
             each once per scope; scopes kept in the order first selected, `workspace` first for restart
             any pattern selecting nothing -> one failure naming every such pattern; nothing is restarted or read
registered deviation, decision:running-environments/provider-tmux/recovery-identity: the reference expands a scope glob over every
session whose name begins "<prefix>-", another workspace's included, and over its `workspace` session
(env_enumerator.py:16-31); each pattern here resolves against its own scope's declared list, as provider-contract.md,
Selection, requires, where the reference seeded one list from the first literal scope (selector_service.py:85-149)
```

### Server environment

```text
# product:tmux-terminal-services, engineering:tmux-environment-boundary
# reference: service_orchestrator/modules/orchestrate/tmux_server.py
every tmux call runs with exactly this environment, built from call.snapshot, never the LaunchEnvironment: the
call's `remove` is every name of the environment OsPrograms gives every child that is not in the list below
(GIT_SSH_COMMAND, LANGUAGE, and LC_ALL included unless the snapshot holds them, so the port's git defaults never seed
the server), and its `env` is the list:
  the snapshot's HOME USER LOGNAME SHELL TERM LANG TMPDIR TMUX_TMPDIR XDG_RUNTIME_DIR SSH_AUTH_SOCK SSH_AGENT_PID
  SSH_ASKPASS KRB5CCNAME DISPLAY XAUTHORITY WAYLAND_DISPLAY DBUS_SESSION_BUS_ADDRESS __CF_USER_TEXT_ENCODING, each
  when set; every LC_* name; and
  PATH=/opt/homebrew/bin:/opt/homebrew/sbin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin
so the call that starts the server seeds its global environment with no scope's values, and a call to a running
server adds none to a session; a tmux call is a helper that carries no scope workload, which provider-contract.md,
Invocation, gives the OsPrograms environment "or less where its epic states": this is the less; panes get their scope
through the Launch line; the reference applies it to new-session only and passes its own environment to the
others, which start no server and change no environment
panes       inherit the server's global environment; the user's ~/.tmux.conf still loads; panes are the server's
            default-command, a login shell, which rebuilds PATH from the user's profile
```

### Base environment and scope sources

```text
# engineering:tmux-environment-boundary, product:tmux-launch-behavior
# decision:running-environments/scope-environment/inherited-environment,
# decision:running-environments/scope-environment/lookup-execution-policy
B   base        the environment OsPrograms gives every child (from call.snapshot), with MANAGED_NAMES of scope-identity.md
                removed; built in tmux/processes.rs, its first reader, and used by every other leaf
S   scope       up            launch_environment(compute(Launch)).env, the env of the call (consumers.md)
                down, status  launch_environment(compute(Observe)).env, command entries masked
                restart       the scope source script with --resolve, run once per scope and only when a selected
                              service has an [env] mapping; its output is S
                logs          none
R   runtime     of one service: S laid over B; then, when env_file is declared, the env-file source script run at
                the service's launch directory with R so far; its output is R
```

Registered deviation, under `decision:running-environments/scope-environment/lookup-execution-policy`: on `up` and
`status` the reference evaluated `winter env <scope> [--resolve]` again in a shell for each service needing it
(`service_orchestrator/modules/orchestrate/internal/subprocess_environment_source.py`); here `S` is the scope's one
computation per fan-out. The pane still runs `winter env <scope> --resolve` itself (Launch line), as the reference's
does. scope-identity.md is
[../../../../delivered/running-environments/scope-environment/spec/scope-identity.md](../../../../delivered/running-environments/scope-environment/spec/scope-identity.md)
and consumers.md
[../../../../delivered/running-environments/scope-environment/spec/consumers.md](../../../../delivered/running-environments/scope-environment/spec/consumers.md).

```text
# reference: service_orchestrator/modules/orchestrate/internal/subprocess_environment_source.py:15-125
scope source      /bin/sh -c '<script><env> -0' winter-service-tmux-env <scope> [--resolve]
                    set -eu; scope_output=$(winter env "$1" ${2:+"$2"}) || exit $?; eval "$scope_output"
env-file source   /bin/sh -c '<script><env> -0' winter-service-tmux-env <file>
                    set -a; . "$1"; status=$?; set +a; [ "$status" -eq 0 ] || exit "$status"
                  <file> is <scope root>/<env_file>; not call.host.is_file -> failure "could not source <file>: file
                  does not exist", before the shell starts
both              cwd: the launch directory; env: the input environment laid over B; stdin null; output captured;
                  <env> is the first of /bin/env, /usr/bin/env, as os.defpath gives it, shell-quoted
                  non-zero exit -> failure "could not <what> (exit N): <stderr trimmed>"
                  stdout split at NUL; an item without "=" or not UTF-8 -> failure; KEY before the first "="
```

### Launch preflight

Everything a launch or restart needs is computed before its first mutating tmux call, signal, or file write.

```text
# product:tmux-launch-behavior, engineering:tmux-environment-boundary
# reference: service_orchestrator/modules/orchestrate/orchestrator_service.py:476-600
per selected service, in launch order:
  1  cwd           CwdAbsolute or CwdOutside (service-declarations.md, Violations) -> failure naming the service
                   registered deviation, decision:running-environments/provider-tmux/reference-corrections (product:tmux-launch-behavior): the reference reports
                   these only from doctor and launches into <scope root>/<cwd> wherever it leads
  2  mapping       EnvKey, EnvNul, or the first EnvReference -> failure naming the service and key
  3  env file      env_file declared and the line sources it (Launch line, sources) and <scope root>/<env_file> is
                   not call.host.is_file -> failure naming the file
                   registered deviation, decision:running-environments/provider-tmux/reference-corrections (product:tmux-launch-behavior): the reference starts the
                   pane, whose `. <file>` fails inside it, and reports the launch as started
  4  resolution    the [env] mapping non-empty: R (above) at the launch directory, with S resolved on up and
                   restart; then each entry in order, its references replaced from R plus the entries resolved before
                   it; an entry with a missing reference is not added
                   any missing -> failure naming the service and every `env.<KEY> -> ${NAME}`
  5  line          the launch line (below)
a preflight failure ends the action before any mutation; services of other scopes and unselected services of this
scope are never read for it, so an unselected service's bad mapping blocks nothing
```

### Launch line

The text sent with `send-keys … Enter` to the pane's shell. `q(s)` is the `quote` of
[env-command.md](../../../../delivered/running-environments/scope-environment/spec/env-command.md), Lines.

```text
# reference: service_orchestrator/modules/orchestrate/status_report.py:26-187
cd q(<launch directory>)
[ && __winter_env="$(winter env q(<scope>) --resolve)" && eval "$__winter_env" ]     sources
[ && set -a && . q(<scope root>/<env_file>) && set +a ]                              sources, mapping non-empty
[ && . q(<scope root>/<env_file>) ]                                                  sources, mapping empty
[ && export q(<KEY>)=<value> ]…                                                       each [env] entry, in order
 && echo q(=== <name> ===)
[ && { <cmd> ; } 2>&1 | OTEL_SDK_DISABLED=true q(<exe>) service tmux-log-writer q(<log file>)
     --rotate-size <rotate_size_bytes> --max-rotations <max_rotations> ]             captured, up and restart alike
[ && <cmd> ]                                                                          cmd not "", and not captured

sources     a feature scope always; the workspace scope only when the service's [env] is non-empty
            (orchestrator_service.py:502): an unmapped workspace service gets neither the scope nor the env file
            in its pane, while its url or cmd probe evaluates both through R: the reference's behaviour, kept under
            decision:visible-gap-policy beside product:tmux-launch-behavior's sources "shared by launch and health
            evaluation"
<value>     the declared value: each reference becomes "${NAME}", every other run of text q()-quoted, nothing at
            all ''; the pane shell expands the references against what its own sources set
<cmd>       as declared, never quoted: it is the operator's shell text
<exe>       call.host.executable(): the path main.rs passes in process::Invocation as `executable`, from
            std::env::current_exe, which `run` hands to the OS host; so the writer is the build that wrote the line,
            and an in-memory invocation names the binary it means rather than the test executable
<log file>  <scope root>/.winter/logs/<name>.log
OTEL_SDK_DISABLED=true keeps the writer's invocation trace-free (engineering:observability-isolation); the reference
ran `<sys.executable> logwriter.py`, a Python artifact the hidden command replaces (decision:rust-replacement)
```

### Layout hook

```text
# reference: service_orchestrator/modules/orchestrate/orchestrator_service.py:304-359,1165-1181; internal/subprocess_layout_hook_runner.py
path        <root>/.winter/config/service-tmux/<layout_hook> for a feature scope, <workspace_layout_hook> for the
            workspace scope; neither declared -> no hook
preflight   not call.host.is_file, or not call.host.is_executable (access X_OK) -> failure before the session
            is created
            (the reference's missing hook raised an uncaught exception after creating it: a Python artifact)
run         the file by its path, no arguments, cwd the scope root, stdin inherited, stdout and stderr captured
environment B, then S (the up call's), then TMUX_PANE removed, then
              WINTER_TMUX_SOCKET=winter  WINTER_TMUX_SESSION=<name>  WINTER_TMUX_WORKTREE_DIR=<scope root>
              WINTER_ENV=<scope>  TMUX=<the hook client value>
            no [env] mapping of any service; a bare `tmux` in the hook reaches the winter server
result      exit 0 -> panes are checked (Up, step 7); any other -> Up, step 6
```

## Flows

### Declared

```text
declared    load (service-declarations.md); each workspace service as DeclaredScope::Workspace, then each project
            service as DeclaredScope::Env, in declaration order; no tmux call
            a DeclarationError -> ProviderFailure naming the file and the fault
```

### Up

```text
# product:tmux-terminal-services, product:tmux-launch-behavior
# reference: service_orchestrator/modules/orchestrate/orchestrator_service.py:257-474, dispatch_service.py:190-212
up(target, env, budget)
 1  load; session name; Target resolution -> Whole, or Services
 2  sessions -> Ownership of the name
      Foreign       -> failure naming the session and the workspace that owns it; nothing changes
      Unmarked      -> failure naming the session: it cannot be proved this workspace's; options: stop it with
                       `tmux -L winter kill-session -t '=<name>:'` once confirmed, or set another service_prefix
                       registered deviation, decision:running-environments/provider-tmux/recovery-identity; the reference treats
                       both as its own running session
      Owned, Whole  -> one notice "already running", naming each declared service whose pane is missing; exit 0;
                       no pane is touched (decision:running-environments/provider-tmux/session-reconciliation)
      Owned, Services -> Partial up below
      Absent        -> continue
 3  order: the selected services (Whole: every declared) in Dependency order; Launch preflight for each
    the layout hook's preflight
 4  prune rotated logs (observation-and-logs.md, Retention); a failure there is one warning and never stops up
 5  create, with the markers; a failure -> failure, nothing created
 6  hook, when declared: the hook client value (failure -> kill the session; failure "torn down")
      run; exit non-zero ->
        windows <= 1 -> kill the session; failure naming the hook, its exit, its stderr, and "torn down"
        windows >= 2 -> the session is kept; failure naming the hook, the window count, and "partial session
                        kept: inspect with `winter service status <scope>`, stop with `winter service down <scope>`";
                        no service command is sent (product:tmux-launch-behavior)
        windows call fails -> failure saying the session may remain
 7  panes; every selected service's target present, else kill the session; failure naming each `<name>@<w>.<p>`
 8  call.host.create_dir_all(<scope root>/.winter/logs, 0o777 before the umask); a failure -> failure, nothing sent
 9  for each service in order: Dependencies (wait); then send its line
      a dependency not ready by its deadline -> failure naming the waiting service, the dependency, the services
      already sent, and the ones not sent; sent services keep running, nothing is torn down
 10 one notice "started in session <name>"
 11 Startup retries over the selected services; any that never stayed up -> failure naming each; the others keep
    running (product:tmux-launch-behavior)
 12 Ok
```

Partial up, the session `Owned`:

```text
# reference: service_orchestrator/modules/orchestrate/orchestrator_service.py:409-474
launchable   each selected service, in Dependency order, whose pane exists and whose pane process has no child;
             a ProcessError from the Process table -> failure naming the service, before any line is sent
             (stop-and-recovery.md, Process table); a service without its pane is skipped without a message
             (decision:running-environments/provider-tmux/session-reconciliation); a running one is left as it is
then         Launch preflight for the launchable only; step 8; step 9 for the launchable; step 10; step 11 over
             the selected services with a launched pane
no hook runs, and no unselected pane is read beyond the panes call or written
```

A partial up of an `Absent` session follows steps 3 to 12 with only the selected services: their panes are checked and
launched, and the session holds whatever the hook created for the rest. Interrupts: `up` defers only around a dependency
poll ([runtime.md](../../../../delivered/parallel-workspaces/component-runtime/spec/runtime.md), Interrupts and
signals); elsewhere SIGINT ends the invocation where it lands. Either way sessions, panes, and sent services stay as
they are.

### Dependency order

```text
# reference: service_orchestrator/modules/orchestrate/orchestrator_service.py:116-184
local dep    a depends_on entry without "/", or with "<scope>/" as its start, which is removed; it counts only
             when it names another selected service
order        Kahn's algorithm over a FIFO queue seeded with the services that have no local dep, in declaration
             order; each dependent is appended once its last edge is removed, so A, B (depends on A), C gives A, C, B; services left in a cycle are appended in
             declaration order, so up never loops
```

### Dependencies

```text
# product:tmux-launch-behavior; reference: service_orchestrator/modules/orchestrate/orchestrator_service.py:635-687,
#   core/internal/subprocess_winter_cli.py
per service, each depends_on entry in declared order:
  pattern    the entry when it holds "/", else "<scope>/<entry>"
  notice     one line "waiting for dependency <pattern>"
  deadline   now + budget, or + 120 s when budget is zero (the reference's fallback for a non-positive
             WINTER_SERVICE_TIMEOUT); one deadline per entry
  poll       Program::Winter ["service", "status", <pattern>, "--json"], cwd root, stdin null, env B, output
             captured, Group::Shared with call.interrupts, so the port defers around the child as value-lookups.md's
             lookup call does; at least one poll, then one per 1.0 s
               an interrupt pending after the call -> the child is already killed; up returns at once and the
               dispatch ends the invocation as provider-contract.md, Fan-out, gives an interrupt during up
               cannot be started -> failure at once naming `winter` and the pattern: polling cannot succeed
               exit non-zero, stdout not a status document, or no services[] entry whose env equals the
               pattern's scope and whose name equals its service segment -> not ready
  ready      health "healthy", or health "unknown" and state "running"
  not ready at the deadline -> step 9's failure
cross-scope and cross-provider patterns are polled the same way; a cross-scope cycle ends at the first deadline,
naming the service and the pattern, never as an unbounded wait
```

### Startup retries

```text
# reference: service_orchestrator/modules/orchestrate/orchestrator_service.py:689-750
candidates  selected services with cmd not "", startup.retries > 0, and a launched pane
settle      one 0.5 s call.host.sleep, then each candidate in declaration order:
              its pane process has a child -> up
              else for attempt 1..=retries: terminate the pane's descendants (stop-and-recovery.md, Termination);
                   Terminated -> one warning per unsent signal, as Termination gives
                   TerminationFailure -> no further attempt and no line sent; the service is named in step 11's
                   failure with the TerminationFailure
                   one notice "retrying <name> (attempt k/n)"; send its line again; sleep retry_delay;
                   a child now -> up, stop retrying
              a ProcessError from the Process table -> no further attempt; the service is named in step 11's
              failure with the error
              never up -> named in step 11's failure
```
