# Instances

One process-compose daemon per scope: where its state lives, how its control endpoint is chosen, the lock that orders
mutations, the supervisor calls, and how an instance is classified before any action. The actions built on these are
[lifecycle-and-recovery.md](./lifecycle-and-recovery.md) and [observation-and-logs.md](./observation-and-logs.md); the
`ServiceProvider` they implement is
[provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md).
Reference locations are paths under `src/process_compose_orchestrator/` of the `winter-service-process-compose`
repository at `7e80304`; the supervisor is process-compose 1.122.0, the version the reference was observed against.

## System

```text
binary        crates/core/src/services/process_compose.rs implements ServiceProvider for Backend::ProcessCompose;
              submodules under services/process_compose/: declarations, config, instance, lifecycle, status, logs,
              doctor. No Python, no extension checkout (product:process-compose-instances)
supervisor    the external `process-compose` program, driven only through its command line over a unix socket
              (-U -u <socket>); the binary makes no HTTP call of its own and runs no daemon of its own
prerequisite  `process-compose` on the PATH of the binary's environment snapshot; 1.122.0 or newer is what
              doctor checks (diagnostics.md)
platform      Linux: /proc is the process table of recovery (lifecycle-and-recovery.md, Session reaping)
```

Visibility, under `decision:running-environments/service-orchestration/provider-landing`: `ProcessCompose`, the
`ServiceProvider` of process_compose.rs, is `pub` and re-exported by name from `lib.rs`; every other item of this epic's
Rust blocks is `pub(crate)` unless its first non-test reader lands after the change that adds it. Such an item is `pub`
and re-exported by name from `lib.rs`, a function with the prefix `pc_` (`pc_socket_path`, `pc_inspect`) and a type with
the prefix `Pc` (`PcScope`, `PcInstance`), and the types of its signature and the fields it exposes are `pub` with it:
so `PcFailure`'s payloads `PcDeclarationError`, `PcFault`, `PcViolation`, `PcField`, and `RenderError` are `pub` once
the variant that holds each lands. The change that adds it can then test it, and the gate finds nothing unused without
an `allow` (`context/standards/rust.md`, Lint attributes, of `winter-workspace`). A re-export is permanent. A change
adds only the items, fields, and variants its own code reads or constructs, or that it re-exports; the rest arrive with
their first reader.

The reference's entrypoint surface that the in-binary provider does not reproduce, each an artifact of the extension
contract that `decision:builtin-service-providers` removes or of Python (`decision:functional-parity`):

| Not reproduced                                                         | Reference                            |
| ---------------------------------------------------------------------- | ------------------------------------ |
| `workflow/service` shim, `python3 -m process_compose_orchestrator.cli` | `workflow/service`, `cli.py:230-262` |
| the argv echo on stderr for `ext verify`                               | `cli.py:232-233`                     |
| the `describe` and `catalog` actions; `declared` replaces both         | `cli.py:46-66`                       |
| exit 2 for an unknown action, 130 for KeyboardInterrupt, 0 on EPIPE    | `cli.py:26-27,252-255`               |
| `WINTER_WORKSPACE_DIR`, `WINTER_SERVICE_TIMEOUT`, `WINTER_ENV` inputs  | `cli.py:69-73,100-106,149-150`       |
| the `on_env_destroy` hook                                              | `hooks/destroy-worktree.sh`          |
| the `[excludes]` manifest table; Exclusion gives its replacement       | `winter-ext.toml`                    |

### State layout

```text
# product:process-compose-instances; reference: core/scope.py:1-57
scope root    <root> for `workspace`; <root>/<env> for a feature scope (the Target's scope, always concrete)
<state>       <scope root>/.winter/process-compose/
  config.json   the project file (supervisor-config.md); replaced through host.replace
  state.json    {"sid": <int>, "socket": "<path>"}; replaced through host.replace
  lock          the scope's advisory lock file; never removed
  .gitignore    "*\n", workspace scope only (Exclusion)
  daemon.log    the daemon's own log (`-L`)
  logs/<name>.log   one per process, written by the supervisor
  pc.sock       the primary control socket, when it fits (Socket layout)
```

### Exclusion

```text
# registered deviation, decision:running-environments/provider-process-compose/reference-corrections
# (product:process-compose-instances;
# decision:builtin-service-providers removes the manifest that declared it): the reference's manifest declared
# [excludes] paths = ["/.winter/process-compose/"], which ws init wrote into the workspace's git exclude file while the
# extension was adopted (winter-ext.toml); with the manifest removed, the provider ignores its own directory instead
workspace scope   whenever Lock creates <root>/.winter/process-compose/ (it did not exist before), and whenever it
                  takes the lock and <state>/.gitignore is absent: host.replace(<state>/.gitignore, "*\n")
                  the `*` ignores everything beneath, the file itself included, so `git status` of the workspace
                  shows nothing of the provider; no git call is made and the exclude file is not touched
feature scope     nothing: <root>/<env>/ is excluded by the `winter-dir/<env>` block that ws init writes for every
                  recorded env (managed-content.md, The workspace exclude file), and <env>/<repo> worktrees never
                  contain <env>/.winter/
a write failure   PcFailure::Io naming the file; the action ends before any supervisor call
```

managed-content.md is
[../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/managed-content.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/managed-content.md).

## Domain

```rust
// crates/core/src/services/process_compose/instance.rs — engineering:process-compose-instance-authority
pub(crate) struct PcScope { pub name: String, pub root: PathBuf }   // identity: Invocation.root and the scope name
                                                                    // only, never a variable of the environment
impl PcScope {
    pub(crate) fn of(workspace_root: &Path, name: &str) -> Self;     // "workspace" -> root; else root/name
    pub(crate) fn is_workspace(&self) -> bool;
    pub(crate) fn state_dir(&self) -> PathBuf;                       // <root>/.winter/process-compose
    pub(crate) fn log_path(&self, service: &str) -> PathBuf;         // <state>/logs/<service>.log
}

pub(crate) struct InstanceState { pub sid: u32, pub socket: PathBuf }   // state.json

pub(crate) enum Instance {
    Absent { socket: PathBuf },                                   // no socket file
    Live { socket: PathBuf, processes: Vec<ProcessInfo> },
    Stale { socket: PathBuf, cause: ControlFailure },            // a socket file, and the list call failed
    Malformed { socket: PathBuf, cause: String },                 // a socket file, the list call exited 0, and its
                                                                  // stdout is not the Process list shape
}
pub(crate) enum ControlFailure { Exit { exit: Exit, stderr: String } }

// One process of `process list -o json`.
pub(crate) struct ProcessInfo {
    pub name: String,
    pub status: String,                // raw: "Running", "Completed", "Error", "Skipped", "Disabled", "Pending", …
    pub is_ready: String,              // raw: "Ready", "Not Ready", "-"; absent reads as "-"
    pub has_ready_probe: bool,         // absent reads as false
    pub pid: u32,                      // absent, null, or 0 reads as 0
    pub restarts: u32,
    pub start_time: Option<String>,    // raw process_start_time; absent or "" reads as None
}

pub(crate) fn socket_path(scope: &PcScope, call: &Invocation<'_, '_>) -> Result<PathBuf, PcFailure>;   // Socket layout
pub(crate) fn inspect(scope: &PcScope, socket: &Path, sup: &mut Supervisor<'_>)
    -> Result<Instance, PcFailure>;                                                            // Classification
```

Files, the process table, signals, and the clock are `call.host`, the `ProviderHost` of
[provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md),
Domain, with its `FileId`, `ProcStat`, `Signal`, and `SignalError`. ProviderHost gains
`fn is_writable_dir(&self, path: &Path) -> bool` (a directory and access(2) W_OK), for Socket layout's
temporary-directory choice.

```rust
// crates/core/src/services/process_compose/lifecycle.rs — every failure of every action; exit 1 each
#[derive(Debug, thiserror::Error)]
pub(crate) enum PcFailure {
    Declarations(PcDeclarationError),
    Render(RenderError),
    VersionTooOld { found: String, required: &'static str },   // up: older than 1.122.0
    VersionUnreadable { stdout: String },              // up: no "Version:" line in `process-compose version`
    RecoveryUnsupported { scope: String, socket: PathBuf },  // not Linux: stale; guidance to stop by hand
    BinaryMissing { left: Option<(String, PathBuf)> },  // names the install URL and 1.122.0; `left`: the scope and
                                                       // socket of an instance down could not stop
                                                       // (lifecycle-and-recovery.md, Down)
    MissingRoot { scope: String, root: PathBuf },
    EndpointTooLong { scope: String, primary: PathBuf, fallback: PathBuf, limit: usize },
    NoMatch { scope: String, pattern: String },        // up, pattern down: no declared service matches
    NoLiveMatch { scope: String, pattern: String },    // down: no process of the instance matches
    NothingToRestart { scope: String },                // names `winter service up <scope>`
    RestartNoMatch { scope: String, globs: Vec<String> },
    ScopeNotConcrete { action: &'static str, scope: String },
    Launch { headline: String, daemon_log_tail: Vec<String> },  // last 20 lines of daemon.log, when readable
    Call { call: String, exit: Exit, stderr: String },  // a call that must succeed: "project update", "down",
                                                        // "start <name>", "stop <name>", "restart <name>"
    Start { cause: String },                           // process-compose could not be started
    Unreachable { scope: String, socket: PathBuf, cause: ControlFailure },
    Malformed { scope: String, socket: PathBuf, cause: String },
    AliveNotAnswering { scope: String, sid: u32, socket: PathBuf },
    FailedBeforeReady { scope: String, services: Vec<String> },
    NotReady { scope: String, budget: Duration, waiting: Vec<String>, log_dir: PathBuf, daemon_log: PathBuf },
    Io { path: PathBuf, cause: String },
}
// ProviderFailure { exit: 1, message: failure.to_string() } for every variant. The reference's exit 2 (unknown
// action) and 130 (KeyboardInterrupt) cannot occur: the dispatch calls only known actions and owns interrupts.
```

## Interfaces

### Socket layout

```text
# product:process-compose-instances; reference: modules/instance/socket_layout.py:1-36
limit       107 bytes on every system, the Linux sun_path size of 108 less its NUL
            (decision:running-environments/provider-process-compose/supervisor-compatibility)
primary     <state>/pc.sock, when its path is at most the limit
fallback    <runtime>/winter-pc-<uid>/<h>.sock
              <runtime>  the snapshot's XDG_RUNTIME_DIR when set and not empty; else Python's tempfile.gettempdir:
                         the first of TMPDIR, TEMP, TMP, /tmp, /var/tmp, /usr/tmp, then host.working_dir(), for
                         which host.is_writable_dir holds
                         none -> PcFailure::Io naming the last candidate: no fallback can be made
              <uid>      getuid(), decimal
              <h>        the first 16 hex digits of SHA-256 over the bytes of the scope root path as built by PcScope
            so two scopes, or two workspaces, never share a fallback unless their scope root paths are equal
neither fits -> PcFailure::EndpointTooLong naming both paths and the limit, and saying to set a shorter
               XDG_RUNTIME_DIR
every action recomputes the choice from the scope alone; nothing records it. The fallback directory is created with
mode 0700 (its parents as needed) only by Launch
```

```rust
// crates/core/src/services/host.rs — ProviderHost gains, for the last fallback candidate; every implementor gains it:
// the OS host answers the working directory of the Context that `run` builds it for, never std::env::current_dir,
// which the library does not call (context/standards/rust.md of winter-workspace); the in-memory host of the unit
// tests answers the path its test set.
fn working_dir(&self) -> &Path;
```

XDG_RUNTIME_DIR, TMPDIR, TEMP, and TMP join the Process inputs of
[command-surface.md](../../../../delivered/parallel-workspaces/component-runtime/spec/command-surface.md) as the
directories that hold a long-pathed scope's control socket.

### Lock

```text
# product:process-compose-instances, engineering:process-compose-instance-authority
# reference: modules/instance/internal/file_instance_state_store.py:34-52
take(scope)   create_dir(<scope root>/.winter), then create_dir(<state>): one level each, never the scope root
              a NotFound from either -> PcFailure::MissingRoot: a root removed at any point is not recreated
              any other io::Error from either, or from host.lock -> PcFailure::Io naming the path
              host.lock(<state>/lock): an exclusive advisory flock; waits without limit; released when the guard
              drops or the process dies
              then Exclusion, for the workspace scope
held by       every up; every down and restart whose scope root is a directory
not held by   status, logs, declared, doctor; down and restart of a scope whose root is gone (Unlocked actions,
              lifecycle-and-recovery.md)
one lock per scope, so scopes never wait on each other; two mutations of one scope run one after the other, each
re-inspecting the instance once it holds the lock
```

### Supervisor calls

```rust
// crates/core/src/services/process_compose/instance.rs — engineering:process-compose-native-control
pub(crate) struct Supervisor<'a> {
    pub programs: &'a dyn RunPrograms,
    pub environment: CallEnvironment<'a>,   // below
    pub diagnostics: &'a mut Diagnostics<'a>,
}
pub(crate) enum CallEnvironment<'a> { Launch(&'a LaunchEnvironment), Base }
```

Every call is `Program::Argv` with `args[0]` `process-compose`, looked up on the child's `PATH` as `find_program` does
([child-processes.md](../../../../delivered/parallel-workspaces/repository-catalog/spec/child-processes.md), as
[value-lookups.md](../../../../delivered/running-environments/scope-environment/spec/value-lookups.md) extends it); cwd
the workspace root; stdin inherited (provider-contract.md, Invocation); `Group::Inherit` with no `interrupts`
(provider-contract.md, Program port); stdout and stderr captured whole; no timeout of the binary's own, as the
reference's `subprocess.run` sets none, so a daemon that accepts a connection and never answers blocks the call for as
long as the supervisor's own client waits
(decision:running-environments/provider-process-compose/supervisor-compatibility)
(`modules/instance/internal/cli_process_compose_client.py:87-91`).

| Call    | argv after `process-compose`                                                 | Exit ≠ 0                             | stderr kept |
| ------- | ---------------------------------------------------------------------------- | ------------------------------------ | ----------- |
| launch  | `up -D -t=false -U -u <socket> -f <state>/config.json -L <state>/daemon.log` | `Launch` "process-compose up failed" | no          |
| list    | `-U -u <socket> process list -o json`                                        | `Instance::Stale` (Classification)   | no          |
| update  | `-U -u <socket> project update -f <state>/config.json`                       | `Call` "project update"              | yes         |
| down    | `-U -u <socket> down`                                                        | `Call` "down"                        | yes         |
| start   | `-U -u <socket> process start <name>`                                        | `Call` "start <name>"                | yes         |
| stop    | `-U -u <socket> process stop <name>`                                         | `Call` "stop <name>"                 | yes         |
| restart | `-U -u <socket> process restart <name>`                                      | `Call` "restart <name>"              | yes         |
| version | `version`                                                                    | doctor fail                          | no          |

```text
# reference: modules/instance/internal/cli_process_compose_client.py:37-112
-U -u <socket>  on every control call: the supervisor's default socket and log paths are per user and shared, so
                no call ever reaches another scope's daemon
stderr kept     each line that is not blank and does not contain "level":"debug" is written as one warning on
                stderr, in order, whether the call succeeded or not
environment     CallEnvironment::Launch(env): the snapshot's child environment with env.remove dropped and env.env
                laid over (consumers.md, Launch environment), for every call of up, down, and status, so the daemon a
                launch starts holds the scope's launch environment and passes it to each process
                CallEnvironment::Base: the child environment with MANAGED_NAMES of scope-identity.md removed
                (provider-contract.md, Invocation), for restart and doctor, which carry no scope values
start failure   process-compose cannot be started (not found between the presence check and the call included)
                -> PcFailure::Start with the operating system's message
presence        find_program("process-compose", the snapshot's PATH) is None -> PcFailure::BinaryMissing; checked where
                lifecycle-and-recovery.md and observation-and-logs.md say, before the action's first call
```

consumers.md is
[../../../../delivered/running-environments/scope-environment/spec/consumers.md](../../../../delivered/running-environments/scope-environment/spec/consumers.md);
scope-identity.md is
[../../../../delivered/running-environments/scope-environment/spec/scope-identity.md](../../../../delivered/running-environments/scope-environment/spec/scope-identity.md).

### Launch

```text
# reference: cli_process_compose_client.py:37-49, 106-111
create_dir_all(socket's directory, 0700)
launch call; exit ≠ 0 -> PcFailure::Launch { "process-compose up failed", tail of daemon.log }
the supervisor detaches its daemon as a session leader of its own and holds the captured pipes no longer
then list every 100 ms until it answers (Classification gives Live) or 15 s have passed since the launch returned
    -> PcFailure::Launch { "process-compose daemon did not come up", tail of daemon.log }
```

### Classification

```text
# product:process-compose-observation, engineering:process-compose-observation-fidelity
# reference: modules/instance/lifecycle_service.py:73-81, cli_process_compose_client.py:57-76
inspect(scope)
  socket file absent                         -> Absent; no call is made, so a missing binary is not needed here
  list exits ≠ 0                             -> Stale { cause: Exit }
  list exits 0, stdout "" or a JSON array of objects, each with a "name"
                                             -> Live { processes }, each object read as ProcessInfo
                                                ("" reads as [])
  list exits 0, any other stdout             -> Malformed { cause: what did not parse }
  creates nothing and writes nothing (product:process-compose-instances: inspection of a missing root creates
  no directory)
registered deviation, decision:running-environments/provider-process-compose/reference-corrections
(engineering:process-compose-observation-fidelity,
product:process-compose-observation): the reference reads output that is not JSON as a stale instance and so may
recover a live daemon's socket (lifecycle_service.py:78-80); here Malformed is never Stale. Every action answers
Malformed with PcFailure::Malformed and changes nothing
```

### Daemon identity

```text
# product:process-compose-recovery, decision:running-environments/provider-process-compose/recovery-platforms
# reference: modules/instance/internal/proc_session_reaper.py:22-43
platform        Linux only: host.os() (ProviderHost, provider-contract.md, Domain) answers "linux". Elsewhere no scan
                is made, state.json is never written, and one warning after Launch says
                crash recovery is not supported on this system; registered deviation under the decision: the
                reference scanned a /proc that was absent and warned that recovery was limited
after Launch    on Linux, scan host.pids() for the first pid whose cmdline holds an argument equal to the socket
                path and whose argv[0] has the file name `process-compose`
                its stat session == pid  -> sid := pid; replace state.json with {sid, socket}
                none, or session != pid  -> one warning: the daemon's session could not be recorded and crash recovery
                                            is limited; state.json is not written
state.json      read: any read, parse, or field error reads as no state (file_instance_state_store.py:18-23)
alive(pid)      signal(pid, Probe): NoSuchProcess -> false; NotPermitted -> true;
                Ok -> true unless stat(pid).state is 'Z'
```

A provider component test over the OS host is a named exception of `context/standards/testing.md`, What a test never
does, of `winter-workspace`: the scan after Launch lists `/proc` and reads `/proc/<pid>/cmdline` and `/proc/<pid>/stat`
of the host, read-only, and the test sends no signal. Its assertions do not depend on what the scan finds; the identity
record is unit-tested over the in-memory host.
