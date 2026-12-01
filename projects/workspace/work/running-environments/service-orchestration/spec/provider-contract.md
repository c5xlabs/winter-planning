# Service provider contract

The built-in service providers: the interface each implements inside the binary, how they become active, and how the
`service` commands dispatch to them. Every provider is part of the binary and no extension supplies one
(`decision:builtin-service-providers`), so the interface is the binary's own; each provider epic implements it and
states only what is particular to its backend. Reference locations are paths under `tools/winter-cli/src/winter_cli/` of
the `winter-workspace` repository at `b57b020`. The environment a provider gives the processes it starts is the launch
environment of [consumers.md](../../../../delivered/running-environments/scope-environment/spec/consumers.md).

## System

```text
providers   docker | process-compose | tmux, compiled into the binary; no Python, no extension checkout
active      a provider whose <root>/.winter/config/service-<backend>/config.toml exists
order       docker, process-compose, tmux     # decision:running-environments/service-orchestration/provider-activation
```

Registered deviations, each under `decision:builtin-service-providers`. The reference tool's surface that this removes:

| Removed                                                                     | Reference                                                        |
| --------------------------------------------------------------------------- | ---------------------------------------------------------------- |
| `[capabilities]` in workspace configuration                                 | `modules/capability/capability_registry_service.py:95-343`       |
| The `capabilities` command                                                  | `modules/capability/`                                            |
| `--service-orchestrator` and `WINTER_SERVICE_ORCHESTRATOR`                  | `modules/service/orchestrator_resolver.py:32,82`                 |
| The `ext` group: `ext new` and `ext verify`                                 | `modules/ext/`                                                   |
| `service describe` and `service ext-services`                               | `modules/service/command.py:409-436`                             |
| The service manifest file and `WINTER_SERVICE_MANIFEST`                     | `modules/service/service_manifest_collector.py:37,92-105`        |
| A provider's configuration under `.winter/config/winter-service-<backend>/` | the extension configuration directory of the invocation contract |

The delivered contracts this overtakes, each passage going with the surface above:

| Delivered spec                                                                                                          | Passages that go                                                                                                                                                                                                                                             |
| ----------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| [command-surface.md](../../../../delivered/parallel-workspaces/component-runtime/spec/command-surface.md)               | Root options, the `--service-orchestrator` row, so the root has four options (`decision:running-environments/service-orchestration/override-removal`); the tree's `capabilities`, `ext`, `service ext-services`, and `service describe` nodes and their rows |
| [runtime.md](../../../../delivered/parallel-workspaces/component-runtime/spec/runtime.md)                               | `RootOptions::service_orchestrator`, What a command receives                                                                                                                                                                                                 |
| [command-registration.md](../../../../delivered/parallel-workspaces/component-runtime/spec/command-registration.md)     | the `service/ext_services.rs` example; `ext` among the four groups of `groups.rs`, so three remain                                                                                                                                                           |
| [results-and-exit-codes.md](../../../../delivered/parallel-workspaces/component-runtime/spec/results-and-exit-codes.md) | `Termination::ProviderNotStarted` and exit `126`; `Scaffold` and the `ext new` and `ext verify` rows                                                                                                                                                         |
| [output-formats.md](../../../../delivered/parallel-workspaces/component-runtime/spec/output-formats.md)                 | the `service ext-services` document, and `capabilities` and `ext verify` under shape B                                                                                                                                                                       |
| [configuration-model.md](../../../../delivered/parallel-workspaces/workspace-configuration/spec/configuration-model.md) | `capabilities` in the merged tables, validation step 3, the merge and overlay rows, and the `capabilities.<slot>` key; `[[service]]` staying raw, overtaken by Activation below                                                                              |

`--service-orchestrator` is then an unknown root option, and `WINTER_SERVICE_ORCHESTRATOR` is read by nothing.

## Domain

`OffsetDateTime` here and in the host is the `time` crate's, 0.3 with the `formatting` and `parsing` features, a
dependency of `winter-workspace-core` for these types, the RFC 3339 bounds of Logs, and its `<ts>` rendering.

```rust
// crates/core/src/services/provider.rs — engineering:service-provider-conformance
// The one interface of a built-in provider. Each provider epic adds one implementation in a module of its own under
// crates/core/src/services/ (docker.rs, process_compose.rs, tmux.rs); nothing outside services/ names one of them,
// but for the lib.rs re-exports of Provider set, Landing.
pub enum Backend { Docker, ProcessCompose, Tmux }          // declaration order is provider order

pub enum DeclaredScope { Workspace, Env }                   // Env: one service per configured env
pub struct Declared { pub name: String, pub scope: DeclaredScope }

// One positional of the reference contract: `<scope>` (every service of the scope) or `<scope>/<service>`, where the
// service segment is a name or a glob (Selection, below).
pub struct Target { pub scope: String, pub service: Option<String> }

pub struct Invocation<'a, 'd> {
    pub root: &'a Path,
    pub service_prefix: &'a str,
    pub ports_per_env: i64,                 // the workspace configuration's [ports] ports_per_env (discovery-and-loading.md)
    pub snapshot: &'a ProcessEnv,           // the binary's environment snapshot (runtime.md); never the live process
    pub files: &'a dyn ReadFiles,           // repository-layout.md; the provider's own configuration is read through it
    pub host: &'a dyn ProviderHost,         // Provider host, below: runtime files, the process table, signals, the clock
    pub programs: &'a dyn RunPrograms,      // child-processes.md; every backend program starts through it
    pub interrupts: &'a Interrupts,
    // A reborrow of the command's, so the dispatch writes between calls; a call off the calling thread gets a
    // buffered one of its own (Threads, below).
    pub diagnostics: &'a mut Diagnostics<'d>,
}

// Sync: the dispatch shares one provider value across the threads of Threads, below.
pub trait ServiceProvider: Sync {
    fn backend(&self) -> Backend;
    // Reads only the provider's own configuration; starts no process. Err: the configuration cannot be read, or is
    // invalid as the provider's epic states.
    fn declared(&self, call: &mut Invocation<'_, '_>) -> Result<Vec<Declared>, ProviderFailure>;
    fn up(&self, call: &mut Invocation<'_, '_>, target: &Target, env: &LaunchEnvironment, budget: Duration)
        -> Result<(), ProviderFailure>;
    fn down(&self, call: &mut Invocation<'_, '_>, target: &Target, env: &LaunchEnvironment)
        -> Result<(), ProviderFailure>;
    fn status(&self, call: &mut Invocation<'_, '_>, target: &Target, env: &LaunchEnvironment)
        -> Result<StatusDocument, ProviderFailure>;
    fn restart(&self, call: &mut Invocation<'_, '_>, patterns: &[String]) -> Result<(), ProviderFailure>;
    // Writes records to `sink` until the backlog is done or, with follow, until the interrupt or `sink` refuses;
    // every process it started is ended and reaped before it returns.
    fn logs(&self, call: &mut Invocation<'_, '_>, patterns: &[String], options: &LogOptions, sink: &mut dyn LogSink)
        -> Result<(), ProviderFailure>;
    // Reads only: starts no server, changes no session, container, or instance, signals nothing, runs no lookup.
    fn doctor(&self, call: &mut Invocation<'_, '_>) -> Vec<DoctorCheck>;
    // The directories under <root>/<env> this provider creates for an env's runtime state, which `ws destroy` removes
    // once every `down` call this provider had for the env returned Ok (destroy.md, Service stop). Pure; the paths
    // need not exist.
    fn env_state(&self, root: &Path, env: &str) -> Vec<PathBuf>;
}

// One check of `winter doctor`, the record of invocation-contract.md, Probe protocol. As a probe_result (Doctor,
// below): message None -> "", remediation None -> null, as the reference's ProbeResult defaults
// (modules/doctor/models.py).
pub struct DoctorCheck { pub name: &'static str, pub status: CheckStatus, pub message: Option<String>,
                         pub remediation: Option<String> }
pub enum CheckStatus { Pass, Warn, Fail }

// An action's failure; `exit` is the provider's code under results-and-exit-codes.md, `Provider`, 1–255.
pub struct ProviderFailure { pub exit: u8, pub message: String }

// Provider results, below
pub struct StatusDocument { pub envs: Vec<EnvStatus> }
pub struct EnvStatus { pub env: String, pub session: Option<String>, pub port_base: Option<i64>,
                       pub services: Vec<ServiceStatus> }
pub struct ServiceStatus { pub name: String, pub state: State, pub health: Health, pub ports: Vec<u16>,
                           pub handle: Option<String>, pub log_path: Option<String>, pub since: Option<String> }
pub enum State { Running, Stopped, Unknown }
pub enum Health { Healthy, Unhealthy, Unknown }

pub struct LogOptions { pub tail: Tail, pub since: Option<OffsetDateTime>, pub until: Option<OffsetDateTime>,
                        pub follow: bool, pub timestamps: bool }
pub enum Tail { Last(u32), All }
pub struct LogRecord { pub ts: Option<OffsetDateTime>, pub env: String, pub svc: String, pub msg: String }
pub struct Closed;                                                                    // the reader closed stdout
pub trait LogSink { fn record(&mut self, record: LogRecord) -> Result<(), Closed>; }   // Closed: stop
```

```rust
// crates/core/src/services/host.rs — what a provider touches beyond ReadFiles and RunPrograms. The OS adapter's file
// half lives in crates/core/src/files.rs, the one library file that names std::fs: every path method, and the /proc
// reads of pids, cmdline, and stat. Its system half lives in crates/core/src/programs.rs, the one library file that
// names rustix, Instant::now, and thread::sleep and reads a clock (context/standards/rust.md of winter-workspace):
// is_executable by access(2), uid, signal by kill(2), now, monotonic, sleep, and os. A unit test substitutes the
// in-memory host of services/host.rs: scripted pids, cmdline, and stat; signal calls recorded, with a scripted
// result; now and monotonic advanced by sleep alone; os as the test sets it. A provider epic that needs more adds it
// here, as "ProviderHost gains", and the same change implements it on every ProviderHost in the tree, the OS host and
// the in-memory host included. Sync: one reference serves every thread (Threads).
pub trait ProviderHost: Sync {
    fn is_dir(&self, path: &Path) -> bool;
    fn is_file(&self, path: &Path) -> bool;                            // a regular file, links followed
    fn is_executable(&self, path: &Path) -> bool;                      // access(2) X_OK
    fn exists(&self, path: &Path) -> bool;
    fn read(&self, path: &Path) -> io::Result<Vec<u8>>;
    fn create_dir(&self, path: &Path) -> io::Result<()>;               // one level; AlreadyExists is Ok
    fn create_dir_all(&self, path: &Path, mode: u32) -> io::Result<()>;
    fn replace(&self, path: &Path, bytes: &[u8]) -> io::Result<()>;    // <name>.tmp beside it, then rename
    fn remove(&self, path: &Path) -> io::Result<()>;                   // NotFound is Ok
    fn remove_dir_all(&self, path: &Path) -> io::Result<()>;           // NotFound is Ok
    fn list_dir(&self, path: &Path) -> io::Result<Vec<OsString>>;      // NotFound -> empty
    fn file_id(&self, path: &Path) -> Option<FileId>;                  // None: no such file
    fn read_from(&self, path: &Path, offset: u64, max: usize) -> io::Result<Vec<u8>>;
    fn lock(&self, path: &Path) -> io::Result<LockGuard>;              // open append, flock(LOCK_EX); blocks
    fn uid(&self) -> u32;
    fn pids(&self) -> Vec<u32>;                                        // /proc numeric entries; unreadable -> []
    fn cmdline(&self, pid: u32) -> Option<Vec<Vec<u8>>>;               // /proc/<pid>/cmdline split at NUL
    fn stat(&self, pid: u32) -> Option<ProcStat>;                      // /proc/<pid>/stat after the last ")"
    fn signal(&self, pid: u32, signal: Signal) -> Result<(), SignalError>;   // kill(2); Probe sends 0
    fn now(&self) -> OffsetDateTime;
    fn monotonic(&self) -> Duration;
    fn sleep(&self, duration: Duration);
    fn os(&self) -> &'static str;   // std::env::consts::OS under the OS host; what the test sets under an in-memory one
}
// Declared in files.rs: the open file under the OS host, nothing under an in-memory one. Dropping it closes the
// file, which releases the flock.
pub struct LockGuard { /* Option<std::fs::File> */ }
pub struct FileId { pub dev: u64, pub ino: u64, pub len: u64, pub modified: OffsetDateTime }
pub struct ProcStat { pub state: char, pub ppid: u32, pub pgrp: u32, pub session: u32, pub start_ticks: u64 }
pub enum Signal { Probe, Term, Kill }
pub enum SignalError { NoSuchProcess, NotPermitted, Other(io::Error) }
```

The OS host's component tests are the named exception of `context/standards/testing.md`, What a test never does, of
`winter-workspace`: they signal and read `/proc/<pid>/stat` of a child the test itself started inside its tree, and kill
that child on cleanup; they may list `/proc`, read only, and read the `cmdline` of the test process and of that child;
`stream_until`'s stop kill is tested the same way, and a child's descendants are witnessed by a FIFO the test holds,
which reads end of file once every writer is gone.

A provider unit test drives its implementation through `ServiceProvider` with a `RunPrograms` and `ProviderHost` of its
own; a component test runs the real backend program from the isolated tree's `PATH`
([test-harness.md](../../../../delivered/parallel-workspaces/component-runtime/spec/test-harness.md)).

Visibility: every item of this spec's Rust blocks but `builtin` is `pub` in its module and re-exported by name from
`lib.rs`, one `pub use` line per module: `Declared` as `DeclaredService`, since `bootstrap::checkout::Declared` holds
`Declared` at the crate root, `Invocation` as `ProviderInvocation`, since `process::Invocation` holds `Invocation` at
the crate root, and `Ended` on the `programs` line. Until a provider epic constructs a `ProviderFailure`, a
`ServiceStatus`, or a `LogRecord`, and `epic:running-environments/resource-provisioning` and
`epic:agent-ready-operation/workspace-diagnostics` call `dispatch_with`, `ReadyRule::RunningAndHealth`, `env_state`, and
`doctor_checks`, nothing in the binary uses them. The re-export lets the slice that lands each item test it, and lets
the gate find nothing unused without an `allow` (`context/standards/rust.md`, Lint attributes, of `winter-workspace`),
as [consumers.md](../../../../delivered/running-environments/scope-environment/spec/consumers.md), Domain, does for
`Launch` and `Observe`.

## Flows

### Activation

```text
# product:provider-binding, decision:builtin-service-providers,
# decision:running-environments/service-orchestration/provider-activation
active providers = each of docker, process-compose, tmux, in that order, whose
                   <root>/.winter/config/service-<backend>/config.toml exists
                   a config.local.toml beside it is the provider's own overlay, merged as its epic states; on its own
                   it activates nothing
nothing else activates, deactivates, or replaces a provider: no configuration key, option, or variable

configuration sets [capabilities], an empty table included
    -> a removed key, as configuration-model.md, Removed keys, refuses `service_orchestrator`: the load fails, and
       the message names .winter/config/service-<backend>/config.toml as the replacement
       `service_orchestrator` names the same replacement, no longer `[capabilities]`
any `service` command, for each backend in order:
    <root>/.winter/config/winter-service-<backend>/config.toml exists, and service-<backend>/config.toml does not
    -> one diagnostic on stderr naming both paths and saying to move the directory; exit 1; no provider is called
no active provider
    -> one diagnostic on stderr naming the three paths; exit 1; no provider is called
       except `service catalog`: {"services": [], "error": <that message>}, exit 0 (output-formats.md)
```

configuration-model.md is
[../../../../delivered/parallel-workspaces/workspace-configuration/spec/configuration-model.md](../../../../delivered/parallel-workspaces/workspace-configuration/spec/configuration-model.md).
A workspace configuration `service` key that is absent or an empty array is accepted; any other value, an array of
tables with an entry or a value of another type such as `service = "none"`, is refused as a removed key the same way,
its message naming the providers' own configuration files. The reference read a `service` that is no array as no entry;
refusing it is a registered deviation under `decision:builtin-service-providers`.

### Ownership

```text
# product:precise-service-selection, product:service-declaration-continuity
# reference: modules/service/service_provider_index.py:28-182; service_dispatch_service.py:138-142
one active provider     it owns every service; `declared` is not consulted for routing
two or more             the index: each provider's `declared`, in provider order
    a provider's `declared` fails
        -> one warning on stderr naming the provider and the cause; that provider owns nothing for this command,
           but still gets a cell for every selected scope on `down` and `status` (Fan-out), so its own load
           failure is that call's failure and a broken configuration never reads as stopped
           # registered deviation, decision:running-environments/service-orchestration/failed-load-ownership: the
           # reference gives such a provider no cell (service_provider_index.py:160-165)
    two providers declare the same name
        -> one diagnostic on stderr naming the service and both providers; exit 1; no provider action is called
the index is built once per command, or once per service-check.md check, by declared_index, and handed to dispatch,
collect_status, await_ready, restart, and logs; so a failed `declared` is warned about once per command
with one active provider, routing ignores the index for ownership, and the index is read only when the command needs
the catalog: `service up --wait`, `service catalog`, and service-check.md read it with ReadDeclared::Always, every
other caller with ReadDeclared::WhenSeveral, which calls no `declared` when one provider is active
Doctor calls each provider's `declared` itself and writes no warning
```

```rust
// crates/core/src/services.rs — the one read of the providers' `declared`, for every caller of Ownership
// `active`'s answer, in provider order; no entry is no active provider
pub struct ProviderIndex<'p> { pub entries: Vec<IndexEntry<'p>> }
// declared None: not read (ReadDeclared::WhenSeveral with one active provider)
pub struct IndexEntry<'p> { pub provider: &'p dyn ServiceProvider,
                            pub declared: Option<Result<Vec<Declared>, ProviderFailure>> }
pub enum ReadDeclared { Always, WhenSeveral }
// Calls each provider's `declared` once, in order, unless `read` says not to; an Err writes Ownership's warning and
// that provider owns nothing.
pub fn declared_index<'p>(ports: &DispatchPorts<'_>, diagnostics: &mut Diagnostics<'_>,
    active: &[&'p dyn ServiceProvider], read: ReadDeclared) -> ProviderIndex<'p>;
// DispatchError::Collision for the first name two providers declare, in provider order, then declaration order.
// dispatch, collect_status, await_ready, restart, and logs refuse with it before any action; `service catalog` and
// Doctor do not read it.
impl ProviderIndex<'_> { pub fn collision(&self) -> Option<DispatchError>; }
```

### Selection

```text
# product:precise-service-selection; reference: modules/workspace/pattern_match.py, provider_invocation.py:95-109
glob        case-sensitive, Python fnmatchcase semantics (`*`, `?`, `[...]`, `[!...]`), applied to one segment at a
            time; a glob never spans the `/`
a provider resolves a Target only against the services it declares:
    service segment absent      every declared service of the scope's kind
    service segment             the declared services whose name the segment matches as a glob; a literal matches
                                only the identical name
and then acts on exactly the backend resource it derives for each resolved (scope, name) and owns: never a prefix
match, never a resource another workspace created under the same name. How a provider derives the name and proves
ownership, and what it does with a Target that resolves to nothing, is its epic's.
```

### Fan-out

`up`, `down`, and `status` are dispatched per cell; `restart` is routed differently, below.

```text
# reference: modules/service/service_dispatch_service.py:112-174; service_fan_out_service.py:146-239;
#            service_status_matrix_service.py:129-218,278-302,391-501; provider_invocation.py:95-109
a pattern is <scope>/<service>, or a bare <scope>, which selects every service of that scope
scope is `workspace` or an env scope: a name the registry records, or an environment present (environments.rs of
winter-workspace: an alias or recorded name whose directory holds a project directory), each once; a literal scope
segment also selects its own name when <root>/<name> is a directory, so an env that exists only as a directory gets a
cell; Restart routing's scope check reads the same env names

cells       one per (provider, scope) the patterns select; env scopes sorted by name, providers in provider order
            within a scope, workspace cells last
            a scope is selected when the scope segment of some pattern matches it as a glob over the scope name;
            `workspace` is matched only by the literal `workspace`, never by a glob
            `status` with no pattern selects every scope
            one provider:  every selected scope gives it a cell
            two or more:   a provider whose `declared` failed: a cell for every selected scope on `down` and `status`
                           # registered deviation,
                           # decision:running-environments/service-orchestration/failed-load-ownership: the
                           # reference gives it none (service_status_matrix_service.py:460-497)
                           otherwise a provider gets a cell for an env scope only when it owns env services, and for
                           `workspace` only when it owns workspace services; when every pattern names a service,
                           also only when one of its services matches a pattern
filters     the service filters of a cell are the distinct service segments of the patterns whose scope segment
            matches the cell's scope, in the order first given
            a bare pattern that matches the scope removes every filter for it
```

Calls per cell. Each call carries exactly one `Target`.

| Service filters of the cell | `up`, `down`                                                   | `status`                                                                    |
| --------------------------- | -------------------------------------------------------------- | --------------------------------------------------------------------------- |
| none                        | one call, `<scope>`                                            | one call, `<scope>/*`                                                       |
| one                         | one call, `<scope>/<service>`                                  | one call, `<scope>/<service>`                                               |
| two or more                 | one call per filter, in filter order, each `<scope>/<service>` | one call, `<scope>/*`; the merged document is then narrowed to the patterns |

So `down alpha/db alpha/api` makes two calls, `down alpha/db` and `down alpha/api`, and never `down alpha`.

Per verb:

| Verb     | Scope environment                                              | Order and failure                                                                                                 | Exit                                             |
| -------- | -------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------- | ------------------------------------------------ |
| `up`     | `compute(Launch)`; command entries run, at most once per scope | calls run one at a time in cell order; the first failure ends the fan-out, and no later call is made              | that failure's code, else `0`                    |
| `down`   | `compute(Observe)`; command entries masked                     | calls run one at a time in cell order; every call is made whatever the earlier ones returned                      | the first failure's code, else `0`               |
| `status` | `compute(Observe)`; command entries masked                     | cells are called concurrently, at most 8 at once (`service_status_matrix_service.py:110-111`); every call is made | the first failure's code in cell order, else `0` |

The scope environment — scope trio, workspace port, bands — is computed once per scope within one dispatch and reused by
every call for that scope, so the per-filter calls of one cell and the cells of several providers share it.
`launch_environment` of the result is the `env` of each call.

```text
# product:service-control-outcomes, engineering:service-selection-authority
no cell selected, `up` or `down`
    -> one diagnostic on stderr naming the patterns; exit 1; no `up` or `down` call is made
compute(Launch) is Err for a scope (consumers.md, Failure by consumer)
    -> that scope's calls are not made; the first of them counts as a failure with code 1, carrying the EnvError
compute(Observe) is Degraded
    -> the call is made with the managed variables; compute's warning is the observation's mark
compute(Observe) is Err(UnknownScope) for an env scope, on `down` and `status`, and on destroy.md's dispatch(Down, [env])
    -> the scope's calls are still made, their LaunchEnvironment removing the managed names and setting WINTER_ENV=<env>,
       WINTER_WORKSPACE_PORT_BASE, and WINTER_SERVICE_PREFIX alone; dispatch and collect_status write one warning on
       stderr naming the env and saying its index and port base are unknown; the cells are not failed for it
       # no index is derived from the name (decision:running-environments/scope-environment/incomplete-launch-refusal),
       # so a provider that needs WINTER_ENV_INDEX or WINTER_PORT_BASE fails its own call
a failure
    -> one diagnostic on stderr naming the provider, the Target, the code, and the failure's message
`up` ended by a failure
    -> then one diagnostic on stderr naming every cell call not made, as <provider> <target>; none when it was the last
    registered deviation, decision:running-environments/service-orchestration/fan-out-diagnostics: the reference
    reports only the exit code (service_fan_out_service.py:146-239, service_reporter.py); both diagnostics are
    stderr only and leave the exit unchanged
interrupt during `up` or `down`
    -> the running action returns; no later call is made; Termination::Aborted { interrupted: true }, exit 1
       (results-and-exit-codes.md, Interrupts and prompts)
interrupt during `status`
    -> no cell not yet started is called; each running call returns; nothing is printed;
       Termination::Interrupted, exit 130 (results-and-exit-codes.md, Exit codes and Interrupts and prompts;
       service_status_matrix_service.py:366-369)
```

`up` and `down` run through `dispatch` (Dispatch, below), which answers each cell call's outcome and writes only
`compute(Observe)`'s warnings; Ownership's warning is written once by `declared_index`, and the command entries write
the failure and not-made diagnostics above from those outcomes.

A call that succeeded is shown only by its effect and the backend's own output: the diagnostics above name what failed
and what was not attempted, so every cell call they do not name completed. Earlier starts are not rolled back.

### Restart routing

```text
# reference: modules/service/service_dispatch_service.py:176-301; provider_invocation.py:112-197
restart <patterns>: no cells; a provider is called at most once, with every pattern routed to it, each exactly as given
no scope environment is computed; a provider whose restarted processes need the scope's values gets them through the
backend running `winter env SCOPE --resolve` (consumers.md, When lookups run)
scope check, per pattern:
    its scope segment — the whole token when the pattern is bare — is `workspace`, or `*`, or matches an env scope
    of Fan-out as a glob in either direction; a literal naming a directory <root>/<name> passes, as it gets a cell
one provider:
    any pattern fails the scope check   -> one diagnostic on stderr naming each such pattern; exit 1; no call
    otherwise                           -> one call with all patterns in the given order
                                           exit: the failure's code, else 0
two or more:
    a pattern matches a service segment-wise, scope against scope and service against service, as a glob in
    either direction; `workspace` matches only exactly; a bare pattern is <scope>/*
    each provider is routed the patterns that match a service it owns, in the given order, each once
    a pattern that fails the scope check, or a <scope>/<service> pattern that matches no owned service
                                        -> one diagnostic on stderr naming each such pattern; exit 1; no
                                           `restart` call
    a provider routed no pattern is not called
    every other provider is called, in provider order, whatever the earlier ones returned; each failure is
    reported as in Fan-out
                                           exit: the first failure's code, else 0
interrupt during `restart`
    -> the running call returns; no later provider is called; Termination::Aborted { interrupted: true }, exit 1
       (results-and-exit-codes.md, Interrupts and prompts)
```

### Implicit workspace start

```text
# reference: modules/service/handler.py:75-97
service up <patterns>:
    no pattern is `workspace` or starts with `workspace/`
        -> first dispatch `up workspace`, best effort; then dispatch the given patterns
           both dispatches are attempted whatever the first returns
           exit: the first non-zero code, the workspace dispatch's before the patterns'
    some pattern is `workspace` or starts with `workspace/`
        -> no implicit dispatch
--wait runs only when every dispatch returned 0, and gates only the given patterns, never the implicit
workspace dispatch
```

`service start` behaves the same, being the same command.

### Logs

```text
# product:aggregate-service-logs, engineering:service-stream-lifecycle,
# decision:running-environments/service-orchestration/log-selection-policy
# reference: modules/service/service_logs_service.py:73-362; log_stream_processor.py
service logs <patterns> [--tail N|all] [--since] [--until] [--follow] [--timestamps]   (command-surface.md)
bounds      a duration in --since or --until is resolved against the clock once, before any provider is called
routing     one provider: it gets every pattern
            two or more: as Restart routing, each provider gets the patterns that match a service it owns, in the
            given order; a pattern that matches none
                -> one diagnostic on stderr naming each such pattern; the others are still served
                   when a provider's `declared` failed and no provider is routed: exit 1, no call
            a provider routed no pattern is not called
each provider honours tail, since, and until natively where its backend can; the binary then applies, per record:
    drop        <env>/<svc> matching no pattern, segment-wise as a glob
    drop        ts outside since..until, both inclusive; a record with no ts is kept, and one warning on stderr says
                time bounds were partly applied
    render      [<ts> ][<env>/<svc> | ]<msg>
                <ts> only with --timestamps, as %Y-%m-%dT%H:%M:%SZ; a record with no ts gets none, and one warning on
                stderr says so
                the <env>/<svc> | prefix unless the patterns are exactly one literal <scope>/<service>
backlog     (no --follow) the routed providers are drained one after another in provider order, through one tail:
            the last N rendered lines over every provider, or all, are printed after the last provider returns
follow      every routed provider runs concurrently, each on its own thread, writing to one bounded queue of 256
            records; lines are printed in arrival order; the binary does not re-apply tail
            a full queue blocks the provider writing to it, never another, so a quiet provider is never starved
failure     a provider's failure: one diagnostic on stderr naming it and its code; its peers continue
            exit: the first failure's code — in follow, in the order providers ended — else 0
interrupt   every provider's `logs` is told to stop through Interrupts; each ends and reaps the processes it started;
            no observed service is touched; Termination::Interrupted, exit 130
stdout closed by the reader
            the sink answers Closed; every provider stops and reaps as on interrupt; Termination::BrokenPipe, exit 1
```

```rust
// crates/core/src/services/route.rs — Restart routing's pattern routing, shared by restart and logs
pub struct Routed<'p> { pub provider: &'p dyn ServiceProvider, pub patterns: Vec<String> }   // provider order
pub struct Routing<'p> { pub routed: Vec<Routed<'p>>, pub scope_failed: Vec<String>, pub unmatched: Vec<String> }
pub fn route<'p>(ports: &DispatchPorts<'_>, index: &ProviderIndex<'p>, patterns: &[String]) -> Routing<'p>;

// crates/core/src/services/restart.rs — `service restart`; re-exported as `service_restart`. Runs `active`, builds
// the index with ReadDeclared::WhenSeveral, routes, calls, and writes every diagnostic of Restart routing; the
// command file maps the answer to a Termination and nothing more
pub struct RestartCall { pub backend: Backend, pub patterns: Vec<String>, pub result: Result<(), ProviderFailure> }
pub enum Restarted {
    NoProvider,
    Refused { scope_failed: Vec<String>, unmatched: Vec<String> },   // no call was made
    Ran { calls: Vec<RestartCall>, interrupted: bool },               // provider order; after an interrupt, none
}
pub fn restart(ports: &DispatchPorts<'_>, diagnostics: &mut Diagnostics<'_>, patterns: &[String])
    -> Result<Restarted, DispatchError>;   // Err: RemovedLayout or Collision, its diagnostic written

// crates/core/src/services/logs.rs — `service logs`, backlog and follow; re-exported as `service_logs`. Runs `active`,
// builds the index with ReadDeclared::WhenSeveral, writes the rendered lines to `out` and every warning and diagnostic
// of Logs to `diagnostics`; the command file maps the answer to a Termination and nothing more
pub enum LogsEnd {
    NoProvider,
    Unrouted { unmatched: Vec<String> },          // a provider's `declared` failed and no provider is routed; no call
    Ran { failures: Vec<(Backend, ProviderFailure)>, unmatched: Vec<String>, interrupted: bool, closed: bool },
}                                                  // failures: in provider order, or in the order providers ended
pub fn logs(ports: &DispatchPorts<'_>, diagnostics: &mut Diagnostics<'_>, patterns: &[String], options: &LogOptions,
    out: &mut dyn Write) -> Result<LogsEnd, DispatchError>;   // Err: RemovedLayout or Collision, its diagnostic written
```

## Interfaces

### Invocation

Each provider implements `ServiceProvider`. For a scoped action, every process the provider starts for it gets the
launch environment `launch_environment` answers for the scope (consumers.md, Launch environment), so a caller's stale
scope identity never reaches a launched service
(`decision:running-environments/scope-environment/inherited-environment`). Standard input is inherited from the binary,
so an interactive service can read the terminal. A helper the provider runs that carries no scope workload — a backend
control or observation call, a process-table query, a dependency poll — gets the environment OsPrograms gives every
child with `MANAGED_NAMES` of
[scope-identity.md](../../../../delivered/running-environments/scope-environment/spec/scope-identity.md) removed, or
less where its epic states, so a caller's stale scope identity never reaches it either.

| Action     | Targets                                 | Scope values                                             |
| ---------- | --------------------------------------- | -------------------------------------------------------- |
| `up`       | one, per Fan-out; patterns are required | `Launch`; the `--timeout` budget, `120.0` s unless given |
| `down`     | one, per Fan-out; patterns are required | `Observe`: command entries masked and not run            |
| `status`   | one, per Fan-out; patterns are optional | `Observe`: command entries masked and not run            |
| `restart`  | patterns, required                      | none                                                     |
| `logs`     | patterns, required                      | none; `LogOptions`                                       |
| `declared` | none                                    | none                                                     |

A `ProviderFailure` is treated as the reference tool treats a provider's exit code: it ends an `up` fan-out and is the
candidate exit of a `down`, `status`, `restart`, or `logs` (results-and-exit-codes.md, `Provider`). Each provider epic
states the codes its failures carry. No action is refused as unknown or unimplemented, and no entrypoint can fail to
start, so the reference tool's codes `2` and `3` from a provider and `126` for an entrypoint do not occur.
results-and-exit-codes.md is
[../../../../delivered/parallel-workspaces/component-runtime/spec/results-and-exit-codes.md](../../../../delivered/parallel-workspaces/component-runtime/spec/results-and-exit-codes.md).

### Dispatch

```rust
// crates/core/src/services/dispatch.rs — the Fan-out of `up` and `down` as one call, for `service up`, `service down`,
// destroy.md, Service stop, and service-check.md's start of a stage's required services. Activation, Ownership,
// Selection, the cells, the scope environment, and the order and failure rules of Fan-out are its; the diagnostics of
// a failed or unmade call are its callers'.
pub enum Verb { Up { budget: Duration }, Down }
pub struct DispatchPorts<'a> {
    pub providers: &'a [Box<dyn ServiceProvider>],   // Provider set, below; builtin(), or a test's own
    pub workspace: &'a Workspace,           // discovery-and-loading.md; root, service_prefix, ports_per_env, envs
    pub snapshot: &'a ProcessEnv,
    pub files: &'a dyn ReadFiles,
    pub host: &'a dyn ProviderHost,
    pub programs: &'a dyn RunPrograms,
    pub interrupts: &'a Interrupts,
}
// The caller runs `active` (its RemovedLayout first) and declared_index; `index` is that one per-command index, and
// its Collision is the only DispatchError dispatch answers. No entry in `index` is NoProvider.
pub fn dispatch(ports: &DispatchPorts<'_>, diagnostics: &mut Diagnostics<'_>, index: &ProviderIndex<'_>, verb: Verb,
    patterns: &[String]) -> Result<Dispatched, DispatchError>;   // dispatch_with and a fresh PerDispatch
// The same, reading each scope's environment from `scopes`, so a caller that already computed a scope hands the
// dispatch that computation: service-check.md passes the provision run's Scopes (execution.md, Scope environments),
// so a handler and the services it requires get one compute(Launch) of their scope per invocation
// (decision:running-environments/resource-provisioning/handler-environment)
pub fn dispatch_with(ports: &DispatchPorts<'_>, diagnostics: &mut Diagnostics<'_>, index: &ProviderIndex<'_>,
    verb: Verb, patterns: &[String], scopes: &mut dyn ScopeEnvs) -> Result<Dispatched, DispatchError>;
// A source of computed scope environments; `get` computes a scope on its first call for that consumer and answers the
// kept result after, so Fan-out's "computed once per scope within one dispatch" holds for every implementation. An
// implementation holds the registry it was built with; `ports` gives the rest of compute's inputs: workspace, files
// and programs as compute's Ports, and interrupts
pub trait ScopeEnvs {
    fn get(&mut self, ports: &DispatchPorts<'_>, diagnostics: &mut Diagnostics<'_>, scope: &str, consumer: Consumer)
        -> &Result<Computed, EnvError>;   // consumers.md, compute; Launch for Up, Observe for Down and status
}
// new for each dispatch, over the registry dispatch reads (lock-and-state.md)
pub struct PerDispatch { /* registry; scope, consumer -> Result<Computed, EnvError> */ }
impl PerDispatch { pub fn new(registry: BTreeMap<String, i64>) -> Self; }
impl ScopeEnvs for PerDispatch { /* … */ }
pub enum Dispatched {
    NoProvider,                              // Activation: no active provider
    NoCell,                                  // Fan-out: no cell selected
    Ran { cells: Vec<CellOutcome>, interrupted: bool },   // every cell call, in cell order, made or not
}
pub struct CellOutcome { pub backend: Backend, pub target: Target, pub result: CellResult }
pub enum CellResult {
    Ok,
    Failed(ProviderFailure),
    Scope(EnvError),                         // compute(Launch) was Err: the scope's first call; consumers.md
    NotMade,                                 // after the failure that ended an `up`, or after an interrupt
}
pub enum DispatchError {
    RemovedLayout { backend: Backend, old: PathBuf, new: PathBuf },   // Activation; no provider is called
    Collision { service: String, first: Backend, second: Backend },   // Ownership; no provider action is called
}
```

| Fan-out behaviour                                                          | `service up`, `service down`                                                                     | destroy.md, Service stop                                                                                                                                | service-check.md, the provision check                                                                                                                                                       |
| -------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Activation, Ownership, Selection, cells, filters, scope environment, order | applies                                                                                          | applies, with the bare pattern `<env>` and `Verb::Down`                                                                                                 | applies, through `dispatch_with` and the provision run's `Scopes`, with one `<scope>/<service>` pattern per token not running and `Verb::Up { budget: 120 s }`; no Implicit workspace start |
| Ownership's warning and `compute(Observe)`'s, on stderr                    | applies; `declared_index` writes Ownership's, once per command; `dispatch` writes only compute's | applies; `declared_index` writes Ownership's; `dispatch` writes only compute's                                                                          | applies; `declared_index` writes Ownership's, once per check; `dispatch_with` writes only compute's                                                                                         |
| `NoProvider`, `NoCell`                                                     | one diagnostic; exit 1 (Activation, Fan-out)                                                     | nothing, and no failure                                                                                                                                 | a failed check, `NoProvider`; `NoCell` is `Unknown`                                                                                                                                         |
| `DispatchError`                                                            | one diagnostic; exit 1 (Activation, Ownership)                                                   | a warning; no state removed; the target does not fail                                                                                                   | a failed check, `Dispatch`                                                                                                                                                                  |
| A `Failed` or `Scope` cell, `NotMade` cells                                | Fan-out's diagnostics; exit the first failure's code                                             | a warning per failed cell; no `NotMade` occurs; the target does not fail                                                                                | a failed check, `Start` or `Scope`, naming the `NotMade` cells                                                                                                                              |
| `compute(Observe)` answers `UnknownScope` for an env scope                 | `down`: as Fan-out gives, the calls made with the three variables and `dispatch`'s one warning   | the calls are made with WINTER_ENV, WINTER_WORKSPACE_PORT_BASE, and WINTER_SERVICE_PREFIX alone, and one warning (destroy.md, Service stop, unrecorded) | not reached: `Verb::Up` computes `Launch`                                                                                                                                                   |
| Interrupt                                                                  | `interrupted`; Termination::Aborted, exit 1                                                      | not deferred: SIGINT ends the invocation as destroy.md gives                                                                                            | `interrupted`: a failed check, then execution.md, Interrupts; Termination::Aborted, exit 1                                                                                                  |

service-check.md is
[../../resource-provisioning/spec/service-check.md](../../resource-provisioning/spec/service-check.md), and execution.md
[../../resource-provisioning/spec/execution.md](../../resource-provisioning/spec/execution.md). destroy.md is
[../../../parallel-workspaces/environment-lifecycle/spec/destroy.md](../../../../delivered/parallel-workspaces/environment-lifecycle/spec/destroy.md);
discovery-and-loading.md is
[../../../../delivered/parallel-workspaces/workspace-configuration/spec/discovery-and-loading.md](../../../../delivered/parallel-workspaces/workspace-configuration/spec/discovery-and-loading.md).

### Provider set

```rust
// crates/core/src/services.rs — engineering:service-provider-conformance, engineering:composition-root
// Fresh values of the implementations compiled into the binary, in provider order, at most one per Backend. A
// command calls it once and keeps the list for the command's length, so each provider value holds per-command state,
// such as a configuration loaded once into a OnceLock, and no state outlives the command or is shared between two
// commands of one process, in-process tests included. Each provider epic adds its own entry; the list is empty until
// the first one lands. A command hands the list to DispatchPorts; a unit test of the dispatch hands its own list of
// test implementations instead.
pub(crate) fn builtin() -> Vec<Box<dyn ServiceProvider>>;
// Activation over ports.providers: the removed-layout check for every Backend in provider order, then the providers
// whose configuration exists, in provider order; Ok of an empty list is no active provider. dispatch, collect_status,
// await_ready, and every `service` command start from it, as do service-check.md's providers and catalog steps and
// destroy.md's env_state.
pub fn active<'p>(ports: &DispatchPorts<'p>) -> Result<Vec<&'p dyn ServiceProvider>, DispatchError>;
```

Landing, under `decision:running-environments/service-orchestration/provider-landing`:

```text
first slice   a provider epic's first slice lands its provider type and its ServiceProvider impl, with env_state
              whole; lib.rs re-exports the type by one name, the exception to Domain's "nothing outside services/
              names one of them", which covers every re-export below
unbuilt       an action whose slice has not landed answers ProviderFailure { exit: 1 } with a message naming the
              action; an unbuilt doctor answers no check
later slices  each wires the method it builds, so its code is reached through the trait
only what     a slice adds only the items, fields, and variants its own code reads or constructs, or that it
is read       re-exports; anything else arrives with its first reader
re-export     an item whose first non-test reader lands in a later slice is pub and re-exported by name from lib.rs,
              with the types of its signature and the fields it exposes pub with it, so private_interfaces holds;
              the re-export is permanent: no later slice removes it
names         a re-exported name carries its backend's prefix: docker_ or Docker, pc_ or Pc, tmux_ or Tmux; the
              shared [[service]] declaration items of provider-tmux's service-declarations.md use decl_ or Decl
closing       the epic's closing slice adds the provider's builtin() entry and its end-to-end tests
```

```text
a Backend with no implementation in ports.providers is not active, whatever file exists: this holds only until the
backend's own epic adds its entry to builtin(); the removed-layout check of Activation still covers that Backend
Context gains host: &dyn ProviderHost, the OS adapter of Domain, built by `run` beside the files and programs, so a
command builds DispatchPorts from its Context, its loaded Workspace, and the list one builtin() call answered, and
names no OS adapter itself
```

### Command entries

```rust
// crates/core/src/services/commands.rs — the one domain call of each of `service up`, `down`, `status`, and `catalog`
// (context/architecture/changes.md, A command, of winter-workspace). Each runs `active`, builds the index once
// (ReadDeclared::Always for `up --wait`, else WhenSeveral), calls dispatch, collect_status, or await_ready, and writes
// every diagnostic of Activation, Ownership, Fan-out, Implicit workspace start, and Readiness; the command file maps
// the ServiceEnd to a Termination and nothing more. Re-exported by name. Called by no other epic: destroy.md and
// service-check.md call dispatch, dispatch_with, collect_status, and await_ready.
pub enum ServiceEnd {
    Success,
    Refused,            // one diagnostic written: no provider, RemovedLayout, Collision, or NoCell -> Termination::Reported
    Failed(u8),         // the first failure's code, 1 for a Scope cell or a timed-out wait -> Termination::Provider
    Aborted,            // an interrupted up or down dispatch -> Termination::Aborted { interrupted: true }
    Interrupted,        // an interrupted status or wait -> Termination::Interrupted
    BrokenPipe,         // stdout closed while `service status` wrote its document
}
pub fn service_up(ports: &DispatchPorts<'_>, diagnostics: &mut Diagnostics<'_>, patterns: &[String], wait: bool,
    timeout: Duration) -> ServiceEnd;
pub fn service_down(ports: &DispatchPorts<'_>, diagnostics: &mut Diagnostics<'_>, patterns: &[String]) -> ServiceEnd;
pub fn service_status(ports: &DispatchPorts<'_>, diagnostics: &mut Diagnostics<'_>, patterns: &[String], json: bool,
    out: &mut dyn Write) -> ServiceEnd;
// `service catalog`: runs `active` and builds the index with ReadDeclared::Always, then writes the document of Provider
// results to `out`, or, with no active provider, {"services": [], "error": …}; Success but for RemovedLayout (Refused)
// and a closed stdout (BrokenPipe)
pub fn service_catalog(ports: &DispatchPorts<'_>, diagnostics: &mut Diagnostics<'_>, out: &mut dyn Write) -> ServiceEnd;
```

```text
service_up   no active provider, RemovedLayout, or Collision ends the command before any dispatch, the implicit
             `up workspace` included: one diagnostic, Refused
             an interrupt during the implicit `up workspace` dispatch: Aborted; no later dispatch and no poll
```

### Status and readiness

```rust
// crates/core/src/services/observe.rs — the status collection of Fan-out, `status`, and the Readiness poll as calls
// that answer structured results and write only compute(Observe)'s warnings; Ownership's is declared_index's. `service status`,
// `service up --wait`, and service-check.md call them; each caller writes its own diagnostics and maps an
// interrupt to its own ending: `service status` and `service up --wait` exit 130 (results-and-exit-codes.md, Exit
// codes); `provision` and `clean` end Termination::Aborted { interrupted: true }, exit 1, as an interrupt
// outside the service paths (execution.md, Interrupts)
pub fn collect_status(ports: &DispatchPorts<'_>, diagnostics: &mut Diagnostics<'_>, index: &ProviderIndex<'_>,
    patterns: &[String]) -> Result<Collected, DispatchError>;
pub enum Collected {
    NoProvider,
    Ran {
        document: StatusDocument,            // merged and narrowed as Provider results gives; failed calls add nothing
        cells: Vec<CellOutcome>,             // every status call, in cell order; Failed or Scope as Fan-out gives
        interrupted: bool,                   // no cell not yet started was called; each running call returned
    },
}

pub enum ReadyRule {
    Health,                                  // Readiness: listed, health not unhealthy; `service up --wait`
    RunningAndHealth,                        // also state running; service-check.md, Check, step 5
}
// Polls collect_status every 1.0 s until a poll passes `rule` or `timeout` has elapsed since the first poll began; at
// least one poll runs. `selected` are the services the patterns select from `index`, read with ReadDeclared::Always,
// as Readiness gives; every poll reuses `index`, so no poll reads `declared` again
pub fn await_ready(ports: &DispatchPorts<'_>, diagnostics: &mut Diagnostics<'_>, index: &ProviderIndex<'_>,
    patterns: &[String], rule: ReadyRule, timeout: Duration) -> Result<Readiness, DispatchError>;
pub enum Readiness {
    NoProvider,
    Ready,
    TimedOut { timeout: Duration, unhealthy: Vec<String>, not_running: Vec<String>, absent: Vec<String>,
               failed_status: Vec<Backend> },   // each service as <env>/<service>; not_running only under
                                                 // RunningAndHealth
    Interrupted,
}
```

`service status` prints `Collected::Ran`'s document with Fan-out's diagnostics and exit; `service up --wait` calls
`await_ready` with `ReadyRule::Health` and writes Readiness's timeout diagnostic from `TimedOut`.

### Backend output

```text
# output-formats.md: stdout carries a command's result alone, and every diagnostic goes to stderr
# results-and-exit-codes.md = ../../../../delivered/parallel-workspaces/component-runtime/spec/results-and-exit-codes.md
no provider lets a backend program it runs during dispatch, collect_status, or await_ready write to the binary's
stdout: a backend's streamed output is written line by line to the call's diagnostics, stderr, and captured output is
parsed or dropped, as each provider epic states (provider-docker's compose-calls.md, `stream` → stderr; process-compose
and tmux capture their calls); a service process a provider starts never holds the binary's stdout
so a caller that writes NDJSON on stdout, `provision --json` and `clean --json`, gets only its own events
there; a provider epic that would pass a backend's output to stdout breaks this contract
```

### Program port

A provider starts every backend program as `Program::Argv` with `Call.group` and `Call.interrupts` of
[value-lookups.md](../../../../delivered/running-environments/scope-environment/spec/value-lookups.md), The child, and
reads a long-running one with `stream` of
[reconciliation.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/reconciliation.md), Commands,
which honours `group` and `interrupts` as `run` does. A follower that must end on request uses:

```rust
// crates/core/src/programs.rs — the program port gains, for every provider's log followers
pub enum Ended { Exit(Exit), Stopped }
// As `stream`, stderr joined to stdout, `line` handed each line as it arrives. `stop` is called after each line and at
// most 100 ms apart while none arrives; once it answers true the child (its group, under Group::Own) gets SIGKILL, is
// reaped, and the call answers Stopped. Err only when the program cannot be started. The default body returns an
// `Unsupported` error, as `stream`'s does.
fn stream_until(&self, call: &Call<'_>, stop: &(dyn Fn() -> bool + Sync), line: &mut dyn FnMut(&[u8]))
    -> io::Result<Ended>;
```

### Threads

```text
# engineering:service-stream-lifecycle; the threads of status cells (Fan-out), Logs follow, and a provider's follow
starts      std::thread::scope only, inside services/ and its children, the one grant for them all: the dispatch's
            status cells, at most 8 at once, and its Logs follow, one thread
            per routed provider; a provider's follow readers inside its own module; every thread is joined before
            the action that started it returns
shared      RunPrograms, ReadFiles, ProviderHost, ServiceProvider, Interrupts, and ProcessEnv are Sync; one reference
            to each serves every thread
own         a call run off the calling thread gets an Invocation of its own, whose diagnostics is a Diagnostics over a
            buffer, with the command's Log; the command's Diagnostics stays with the calling thread
replay      status  each cell's buffer is written to the command's Diagnostics whole, in cell order, after every cell
                    returned, so a cell's lines stay together whatever order the cells finished in
            follow  each complete line a provider writes is sent over Logs' bounded queue of 256, in order with
                    its records; the calling thread writes it to stderr when it takes it, so diagnostics keep
                    arrival order; what is left in a buffer without a newline when the provider returns is written
                    then, with a newline
            a provider's own follow readers write diagnostics through the calling thread of its `logs`, which alone
            holds call.diagnostics
serial      up, down, restart, a backlog logs, declared, and doctor run on the calling thread with a reborrow of the
            command's Diagnostics
```

`context/architecture/structure.md` of `winter-workspace` gains `services/` beside `bootstrap.rs` as a module that may
start scoped threads, as above.

### Doctor

```rust
// crates/core/src/services.rs — what `winter doctor` takes from the providers, in the order below; reads only, as
// ServiceProvider::doctor does. Nothing in this epic calls it: epic:agent-ready-operation/workspace-diagnostics does.
pub struct SourcedCheck { pub source: &'static str, pub check: DoctorCheck }   // service-<backend> or services
pub fn doctor_checks(ports: &DispatchPorts<'_>, diagnostics: &mut Diagnostics<'_>) -> Vec<SourcedCheck>;
```

```text
# epic:agent-ready-operation/workspace-diagnostics owns `winter doctor`; this is what it takes from the providers
# reference: modules/doctor/doctor_service.py, run; extension_probe_service.py; capability_probe_service.py
position    after the workspace probes and before the provision-manifest, skill, and agent probes, where the
            reference runs each extension's probes
for each backend, in provider order:
    removed layout: <root>/.winter/config/winter-service-<backend>/config.toml exists and
    service-<backend>/config.toml does not
        -> one Fail check, name "configuration layout", message naming both paths, remediation: move the
           directory; no other check for that backend; doctor goes on
    active
        -> `declared` first, called directly, not through declared_index, so doctor writes no warning on stderr;
           Err -> one Fail check, name "configuration", message the failure's message,
           remediation naming <root>/.winter/config/service-<backend>/config.toml
           # registered deviation, decision:running-environments/service-orchestration/doctor-provider-sources:
           # the reference's
           # capabilities probe failed an invalid binding but read no provider configuration
           then every DoctorCheck of `doctor`, in the order returned
    inactive -> nothing
no backend active
    -> one Warn check, source "services", name "providers", message "no service provider is active",
       remediation naming <root>/.winter/config/service-<backend>/config.toml for each backend
    # registered deviation, decision:running-environments/service-orchestration/doctor-provider-sources: the
    # reference adds one "slot: services" probe under source "capabilities", failing an invalid binding and warning
    # "no provider installed" when none is bound (capability_probe_service.py)
each provider check is one probe_result, source service-<backend>; message None -> "", remediation None -> null
    # registered deviation, decision:running-environments/service-orchestration/doctor-provider-sources: the
    # reference's source is the extension's prefix, wst, wsp, and winter-service-docker as shipped
    # (extension_probe_service.py; modules/workspace/extension_manifest.py:317-318)
a Fail is a failed probe (results-and-exit-codes.md, Exit codes: any failed `doctor` probe, exit 1)
```

### Provider results

`status` answers `StatusDocument`; `service status --json` prints the merged result:

```json
{"envs": [{"env": "alpha", "session": "winter-alpha", "port_base": 4020,
           "services": [{"name": "api", "state": "running", "health": "healthy", "ports": [4021],
                         "handle": "winter-alpha:api", "log_path": "/abs/api.log", "since": "2026-01-01T00:00:00Z"}]}]}
```

| Field                          | Type                                  | When unknown |
| ------------------------------ | ------------------------------------- | ------------ |
| `envs[].env`                   | string                                | —            |
| `envs[].session`               | string or null                        | null         |
| `envs[].port_base`             | integer or null                       | null         |
| `envs[].services[].name`       | string                                | —            |
| `…state`                       | `running` \| `stopped` \| `unknown`   | `unknown`    |
| `…health`                      | `healthy` \| `unhealthy` \| `unknown` | `unknown`    |
| `…ports`                       | array of integer                      | `[]`         |
| `…handle`, `log_path`, `since` | string or null                        | null         |

```text
# product:truthful-service-readiness; reference: modules/service/status_merge.py:18-60
merge       the cells' documents in cell order: envs in the order first seen; for an env seen again, its services
            are appended and `session` and `port_base` are the first non-null; no service is deduplicated
narrow      when a cell had two or more filters, its services are kept only when <env>/<name> matches a pattern
a failed `status` call
            contributes nothing to the document; Fan-out's diagnostic names it, and its code makes the exit non-zero,
            so a document printed with a non-zero exit is known to be incomplete
```

Without `--json`, `service status` prints the same merged document as text, as the reference tool does
(`modules/service/service_reporter.py`, `_render_human`); output-formats.md leaves this layout to this spec:

```text
no env in the document    one line, "no services"
each env, in order        a blank line before every env but the first
                          "<env>  session=<session or ->  port_base=<port_base or ->"
                          then the aligned columns of output.rs's human table, headers
                          SERVICE  STATE  HEALTH  PORTS  SINCE  HANDLE, one row per service in document order
                          PORTS: the ports joined by ", ", or "-" when none; SINCE and HANDLE: the value, or "-"
styling                   none: the reference's bold header and state colours are left out, since styles are not
                          contract (output-formats.md, Human output)
```

output-formats.md is
[../../../../delivered/parallel-workspaces/component-runtime/spec/output-formats.md](../../../../delivered/parallel-workspaces/component-runtime/spec/output-formats.md).

`service catalog` answers the merged `declared` of every active provider as `workspace/<name>` for a workspace service
and `*/<name>` for an env service, workspace names first, each group sorted
(`modules/service/service_catalog_service.py`). A provider whose `declared` fails is left out, as in the reference tool,
with one warning on stderr naming it; the exit stays `0`. A name two providers declare is listed once, as the
reference's sets merge it (`ServiceCatalog`), with no diagnostic: the collision is refused where it would route an
action (Ownership).

`logs` writes `LogRecord`s. A provider attributes every record to its scope and service; a backend line it cannot
attribute is dropped by the provider, never passed on with an invented `env` or `svc`.

### Readiness

```text
# product:truthful-service-readiness, decision:running-environments/service-orchestration/readiness-enforcement
# reference: modules/service/service_readiness_service.py; modules/service/handler.py:86-97
service up --wait [--timeout SECONDS]:        default 120.0
    after every up dispatch returned 0, collect `status` for the given patterns, the same way `service status` does
    a poll is READY when every `status` call succeeded, every service the patterns select from the providers'
    `declared` appears in the merged document, and none has health == "unhealthy"
        "healthy" and "unknown" both pass, so a service with no probe is not held
        a failed `status` call is not READY
        a selected service absent from the merged document is not READY
    READY                              -> exit 0
    not READY and the timeout has elapsed since the first poll began
                                       -> exit 1; one diagnostic on stderr carrying the timeout, the patterns,
                                          each still-unhealthy service as <env>/<service>, each selected service
                                          absent from the document, and each provider whose `status` failed
# registered deviation (decision:running-environments/service-orchestration/readiness-enforcement,
# decision:rough-parity): the reference passes a poll with no parseable document or no services
    not READY otherwise                -> wait 1.0 s, poll again
    interrupt while polling            -> exit 130
at least one poll always runs, so `--timeout 0` still passes when the first poll is READY
no provision state is recorded or consulted; nothing gates `up` on an earlier `provision`
```
