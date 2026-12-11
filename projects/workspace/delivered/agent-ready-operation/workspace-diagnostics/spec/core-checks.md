# Core checks

Steps 1, 2, 3, and 7 of [doctor.md](./doctor.md), Run order (`engineering:health-result-isolation`,
`engineering:builtin-diagnostic-authority`). Each case marked `decision:reference-crashes` below is a registered
deviation: the reference ends `winter doctor` with a traceback, and here it is a `fail` of the check that met it.

## Domain

```rust
// crates/core/src/doctor/workspace.rs — product:workspace-health-inventory
pub(super) fn core(ports: &Ports<'_>, workspace: &Workspace, registry: &Registry) -> Vec<ProbeResult>;

// crates/core/src/doctor/envs.rs
// state_registry::read_in_order(files, root), once per run; Err is kept, never read as empty
// (decision:parallel-workspaces/workspace-configuration/state-read-failures)
pub(super) type Registry = Result<Vec<(String, i64)>, ConfigError>;
pub(super) fn env_dirs(files: &dyn ReadFiles, root: &Path) -> io::Result<Vec<String>>;
pub(super) fn port(files: &dyn ReadFiles, workspace: &Workspace, registry: &Registry, dirs: &io::Result<Vec<String>>)
    -> Vec<ProbeResult>;
pub(super) fn env_bands(workspace: &Workspace, registry: &Registry, dirs: &io::Result<Vec<String>>) -> Vec<ProbeResult>;

// crates/core/src/doctor/provision.rs — engineering:health-shared-judgement
// Every fault, not the first: faults reuse termination::ProvisionEntryError for their text; RequiredServicesType
// is never produced. `entries` counts every element of every sub-target array.
pub(super) struct Lenient { pub faults: Vec<ProvisionEntryError>, pub entries: usize }
pub(super) fn lenient(provision: &RawTable, projects: &[ProjectRepository]) -> Lenient;   // pure
pub(super) fn provision(workspace: &Workspace) -> Vec<ProbeResult>;
```

`Workspace`, `RawTable`, and `ProjectRepository` are `config_model`'s
([configuration-model.md](../../../../delivered/parallel-workspaces/workspace-configuration/spec/configuration-model.md));
the state file and its read are
[lock-and-state.md](../../../../delivered/parallel-workspaces/workspace-configuration/spec/lock-and-state.md),
`.winter/state.toml`; `ProvisionEntryError` and the `[provision]` keys are
[provision-declarations.md](../../../../delivered/running-environments/resource-provisioning/spec/provision-declarations.md).

## Core

Source `core`, in this order (`modules/doctor/core_probe_service.py:51-66`). `<root>` is `workspace.root`.

### `git binary`

```text
# reference: modules/doctor/core_probe_service.py:24,27,70-118; core/internal/local_subprocess_runner.py:220-250
call     programs.run: Program::Git, ["--version"], cwd <root>, no timeout, Stdin::Null, Group::Inherit, no overlay;
         no operation span    # cwd and stdin are hardening: the reference inherits both, with no observable change
out      stdout and stderr decoded as UTF-8, an invalid byte replaced by U+FFFD
# `run` is Err row: the reference's runner answers exit -1, the error as stderr (local_subprocess_runner.py:246-247)
```

| Condition                                                       | Status | Message                                         | Remediation |
| --------------------------------------------------------------- | ------ | ----------------------------------------------- | ----------- |
| `run` is Err (git cannot be started, absent from PATH included) | fail   | the start error's text                          | none        |
| exit not `Code(0)`                                              | fail   | stderr trimmed, else `git exited non-zero`      | none        |
| no match of `git version (\d+)\.(\d+)` in stdout                | warn   | `unrecognized version string: <stdout trimmed>` | none        |
| `(major, minor) < (2, 20)`                                      | warn   | `git <major>.<minor> (recommend >= 2.20)`       | none        |
| otherwise                                                       | pass   | `git <major>.<minor>`                           | none        |

### `.winter/config.toml`

Always one `pass`, message `parses`: a run reaches this step only after the load succeeded (doctor.md, Flows), so the
file is not read again (`core_probe_service.py:143-168`; product:diagnostic-startup-failure).

### `project repo: <name>`, `standalone repo: <name>`

```text
# reference: modules/doctor/core_probe_service.py:172-202; modules/workspace/repository_factory.py:57-75,103-133
project     each of config.project_repositories in order; <path> := location(<root>, "projects/<common.name>")
standalone  each of config.standalone_repositories in order, one with `extension = false` included;
            <path> := standalone_location(<root>, common.name, path)
```

| Condition                    | Status | Message                         | Remediation                                                 |
| ---------------------------- | ------ | ------------------------------- | ----------------------------------------------------------- |
| `!files.is_dir(<path>)`      | fail   | `missing directory <path>`      | ``Run `winter ws init` to clone declared repos.``           |
| `!files.exists(<path>/.git)` | fail   | `not a git repository (<path>)` | ``Remove the stray directory and re-run `winter ws init`.`` |
| otherwise                    | pass   | `<path>`                        | none                                                        |

### `env: <env>`

```text
# reference: modules/doctor/core_probe_service.py:206-254,362-372;
#            modules/workspace/internal/read_workspace_repository.py:80-139
envs     environments::present(files, <root>, config, registry): the known-env rule of the environment registry
         (aliases, then recorded names; a <root>/<name> directory holding a directory named as a project; by index)
per env, per project of config.project_repositories in order, wt := <root>/<env>/<project>:
  !files.is_dir(wt)                               -> "<project> missing"
  b := `git rev-parse --abbrev-ref HEAD`, Program::Git, cwd wt, as git binary's call; stdout trimmed
       (core_probe_service.py:371)
       start error, exit not Code(0), or b empty  -> "<project> branch unknown"
       b != <env>                                 -> "<project> on `<b>` (expected `<env>`)"   # detached: b is "HEAD"
       # pinned projects too: every worktree of an env is on the branch named after it
# `registry` is Err row: decision:reference-crashes, and an unparsable file
#   decision:parallel-workspaces/workspace-configuration/state-read-failures
# `present` is Err row: decision:reference-crashes (modules/workspace/internal/read_workspace_repository.py:87 raises)
```

| Condition         | Status | Name         | Message                                                 | Remediation                                            |
| ----------------- | ------ | ------------ | ------------------------------------------------------- | ------------------------------------------------------ |
| any problem       | fail   | `env: <env>` | the problems joined by `"; "`                           | ``Run `winter ws init <env>` to reconcile worktrees.`` |
| none              | pass   | `env: <env>` | `<number of project repositories> worktrees consistent` | none                                                   |
| `registry` is Err | fail   | `envs`       | `failed to enumerate envs: <the ConfigError>`           | none                                                   |
| `present` is Err  | fail   | `envs`       | `failed to enumerate envs: <the InternalError>`         | none                                                   |

When an `envs` row is written, no `env:` row is.

### `extension symlinks`

```text
# reference: modules/doctor/core_probe_service.py:258-304
dirs      <root>/.claude/agents, <root>/.claude/skills, <root>/.codex/skills; .opencode is never read
skip      none of the three is_dir -> no result
orphan    an entry e of a listed dir with files.read_link(e) Some and !files.exists(e); read_link Err is no link
          reported as its path relative to <root>, as text: ".claude/skills/x-old"
unlisted  a dir that is_dir and whose files.entries fails -> "cannot list <dir relative to <root>>: <cause>"
          # registered deviation, decision:reference-crashes: the reference's iterdir raises (core_probe_service.py:282)
```

| Condition                | Status | Message                                                                                      | Remediation                                                 |
| ------------------------ | ------ | -------------------------------------------------------------------------------------------- | ----------------------------------------------------------- |
| orphans or unlisted dirs | fail   | `orphaned symlink(s): <orphans sorted, joined ", ">`, then each unlisted text, joined `"; "` | ``Run `winter ws init` to prune stale extension symlinks.`` |
| neither                  | pass   | `no orphaned symlinks`                                                                       | none                                                        |

The `orphaned symlink(s)` part is left out when there is no orphan.

### `AGENTS.md shim`

```text
# reference: modules/doctor/core_probe_service.py:308-360
c := files.is_file(<root>/CLAUDE.md), a := files.is_file(<root>/AGENTS.md)     # links followed
neither -> no result
both    -> CLAUDE.md read as UTF-8, trimmed of white space as Python's str.strip, compared with "@AGENTS.md"
```

| Condition                                      | Status | Message                                                                                 | Remediation                                                                                          |
| ---------------------------------------------- | ------ | --------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------- |
| `c && !a`                                      | fail   | `CLAUDE.md exists but AGENTS.md is missing`                                             | ``Create AGENTS.md with the canonical body and reduce CLAUDE.md to a single `@AGENTS.md` import.``   |
| `a && !c`                                      | fail   | `AGENTS.md exists but CLAUDE.md is missing`                                             | ``Create CLAUDE.md containing a single `@AGENTS.md` import so Claude Code retains its entry point.`` |
| both, CLAUDE.md cannot be read or is not UTF-8 | fail   | `cannot read CLAUDE.md: <cause>`                                                        | none                                                                                                 |
| both, trimmed text is not `@AGENTS.md`         | fail   | `CLAUDE.md is not the @AGENTS.md shim (body has drifted back or shim points elsewhere)` | ``Reduce CLAUDE.md to a single `@AGENTS.md` import and move its body into AGENTS.md.``               |
| both, trimmed text is `@AGENTS.md`             | pass   | `CLAUDE.md is the @AGENTS.md shim`                                                      | none                                                                                                 |

The unreadable row is a registered deviation, `decision:reference-crashes`: the reference's `read_text` raises
(`core_probe_service.py:346`).

## Registry and env discovery

Core's `env:` rows read `environments::present`; Port and Env bands read `env_dirs`, as in the reference.

```text
# reference: modules/doctor/env_discovery_service.py:27-59
env_dirs(root)
  each entry n of files.entries(<root>) with files.is_dir(<root>/n), its name shown lossily when not UTF-8,
  holding a child c with files.is_dir(<root>/n/c) and files.is_file(<root>/n/c/.git)    # a worktree's .git file;
                                                     # a checkout's .git directory does not count, so projects/ and
                                                     # .winter/ext/ are not envs
  a child listing that fails -> that entry is no env, no message (env_discovery_service.py:57-58)
  sorted by name                                     # the reference's os.listdir order is unspecified
  <root> cannot be listed -> Err                     # registered deviation, decision:reference-crashes:
                                                     # env_discovery_service.py:37 raises
```

## Port

Source `port` (`modules/doctor/port_probe_service.py:50-192`). `aliases` := `config.ports.env_aliases`, `n` :=
`config.ports.envs_per_workspace`, `a` := `aliases.len()`.

### `port config invariant`

Always one `pass`, message `envs_per_workspace=<n> >= len(env_aliases)+2=<a+2>`: the load refuses `n < a + 2`
(`ConfigError::EnvsPerWorkspaceTooSmall`; reference `config/workspace.py:271-276`), so the reference's `fail` row
(`port_probe_service.py:70-81`) is unreachable in both tools and is not built.

### Registry drift

```text
# reference: modules/doctor/port_probe_service.py:85-192; modules/workspace/env_index.py:48-69
registry Err   -> one fail "registry drift", message the ConfigError, no remediation; nothing else below
                  # registered deviation: the reference crashes on an unreadable or undecodable file
                  # (decision:reference-crashes) and reads an unparsable one as empty
                  # (decision:parallel-workspaces/workspace-configuration/state-read-failures)
dirs Err       -> one fail "registry drift", message "cannot list <root>: <cause>"; nothing else below
                  # registered deviation, decision:reference-crashes
valid(i)       := 1 <= i <= a, or a + 2 <= i <= n
then, each pass over the registry in file order unless stated, one warn per hit, name "registry: <name>":
```

| Pass                                                                       | Message                                                                                    | Remediation                                                                                                                   |
| -------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------- |
| (a) `!files.is_dir(<root>/<name>)`                                         | `registry entry (index=<i>) has no env directory (<root>/<name>) — stale entry`            | ``Run `winter ws destroy <name>` to remove the stale registry entry, or re-run `winter ws init <name>` to recreate the env.`` |
| (b) each of `dirs`, in its order, not a recorded name                      | `env directory exists but has no registry entry — created before the registry or manually` | ``Run `winter ws init <name>` to record it in the registry.``                                                                 |
| (c) `!valid(i)`, `i == 0`                                                  | `recorded index 0 is reserved (index 0 must never be assigned)`                            | ``Run `winter ws destroy <name>` and re-init to get a valid index, or increase envs_per_workspace in .winter/config.toml.``   |
| (c) `!valid(i)`, `i == a + 1`                                              | `recorded index <i> is the buffer slot (N+1=<i>) — never assigned by the allocator`        | same                                                                                                                          |
| (c) `!valid(i)`, otherwise (negative included)                             | `recorded index <i> is outside the valid range (alias slots 1..<a>, hash band <a+2>..<n>)` | same                                                                                                                          |
| (d) by name, ascending code point: `i` already held by an earlier name `f` | `index <i> is shared with env '<f>' — duplicate assignment detected`                       | ``Run `winter ws destroy <name>` and re-init to get a unique index.``                                                         |

No hit in any pass -> one `pass`, name `registry drift`, message
`<registry.len()> registered, <dirs.len()> on disk — consistent`. One name can be hit by several passes, each its own
row. A boolean recorded index reads as 1 or 0 (lock-and-state.md); an alias recorded off its position is no finding here
(that is `env_index::findings`, which doctor does not call).

## Env bands

Source `env-vars` (`modules/doctor/env_bands_probe_service.py:44-81`).

```text
named     config.env.named; empty -> no result (a band without a variable is not in it)
known     dirs ∪ the registry's names                    # union: an env mid-init or pre-registry is known
registry Err, or dirs Err
          -> one fail "env bands", message the ConfigError or "cannot list <root>: <cause>", no remediation; no
             env band rows                               # registered deviation, as Port
per name of named, ascending code point, not in known -> one warn:
  name         env band: <name>
  message      [env.<name>.vars] names an env that does not exist — never rendered for any scope
  remediation  If `<name>` is a typo for an existing env, fix the table name in .winter/config.toml. If it is
               intentionally kept for an env you plan to re-init later, no action is needed — the band stays dormant
               until an env named `<name>` exists again.
```

Never `fail` for an unknown band, and never checked against `env_aliases`.

## Provision

Source `provision`, name `provision manifest: project` for every result; no remediation. Input
`workspace.config.provision`, the merged `[provision]` kept raw at load; one that is not a table is already empty
(`config/workspace.py:294-296`). `projects`: the explicit names of `config.project_repositories` (`explicit_name`), as
`parse_handlers` reads them.

```text
# engineering:health-shared-judgement; reference: modules/provision/manifest_probe_service.py:23-60,63-330,371-378
empty table             -> no result
per key, document order:
  not dependency, resource, data               -> UnknownSubtarget; next key
  value not an array                           -> NotTableList { found }; next key
  per element i, in order:
    not a table                                -> NotTable { found }; next element
    then every row below that applies, in this order; each is one fault, none stops the entry:
      unknown keys (allowed: scope apply destroy reset clean required_services project name), sorted -> UnknownKeys
      scope absent -> MissingScope; scope not one of the three strings -> InvalidScope { value: config_value(scope) }
          # an array or table scope: registered deviation, decision:reference-crashes: the reference's set
          # membership test raises TypeError (manifest_probe_service.py:154)
      apply: absent -> Command { Apply, Missing }; "" -> EmptyString; [] -> EmptyList; an item not a string ->
             the first item that is not a string or is "": one fault, ItemNotString { item, found } or EmptyItem { item }; neither a
             string nor an array -> WrongType { found }
      destroy, reset, clean: each when present, the same faults
      required_services present under dependency -> RequiredServicesNotAllowed      # its type is not checked
      project present:
          scope valid and not feature-environment -> ProjectNotAllowed { scope }
          then: not a non-empty string -> ProjectType; else not in projects -> ProjectUnknown { declared: sorted }
      name present:
          not a non-empty string -> NameType
          else, scope valid: already seen in that scope, across all keys -> NameDuplicate { name, scope };
                             else recorded as seen        # recorded whatever other faults the entry has
faults non-empty        -> one fail per fault, in order, message the fault's text
faults empty            -> one pass, message "<entries> provision handler(s) valid"   # {dependency = []} gives 0
```

Not `provision::parse_handlers`, which stops at the first fault (`engineering:health-shared-judgement`).

Registered deviation, `decision:workspace-provision-handlers`: no extension `winter-ext.toml` is read, and no
`provision manifest: <prefix>` result is written (`modules/provision/manifest_probe_service.py:380-426`).
