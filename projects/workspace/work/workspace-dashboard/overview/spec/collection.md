# Collection

What one refresh of the overview reads: the configuration with its last-good fallback, the workspace table, the
environments with their worktrees and tmux state, and the source checkouts, each probe failing alone. The screen that
draws it is [workspace-screen.md](./workspace-screen.md); the environment refresh of the worktree detail reuses
[Environment](#environment) ([detail-screens.md](./detail-screens.md)); failures go to the history of
[error-history.md](./error-history.md); work, generations, cancellation, `WorkerPorts`, `Outcome`, and the launch load
`Session.launch` are [runtime.md](./runtime.md); the root span is [session-tracing.md](./session-tracing.md). The
worktree probe, `Probed`, `feature_branch`, and the layout resolution are `ws status`'s,
[status.md](../../../../delivered/parallel-workspaces/coordinated-git/spec/status.md), whose `collect` ends at the first
failing worktree and is not called here. Reference locations are paths under `tools/winter-cli/src/winter_cli/` of the
`winter-dev` repository at `6c2eca0`; "WSS" is `modules/workspace/workspace_snapshot_service.py`, "DSS"
`modules/workspace/dashboard_snapshot_service.py`, "ESS" `modules/workspace/env_status_service.py`, "TUI"
`modules/tui/`, "RRR" `modules/workspace/internal/read_repo_repository.py`, "RWR"
`modules/workspace/internal/read_workspace_repository.py`; the tmux badge is `.winter/ext/service-tmux/plugin.py` of the
same repository and commit.

## Domain

```rust
// crates/core/src/dashboard/collect.rs — engineering:dashboard-tolerant-collection,
// engineering:dashboard-observation-consistency, product:dashboard-workspace-overview
/// One accepted refresh: everything is read from `workspace`, one loaded configuration.
pub(crate) struct Overview {
    pub workspace: Arc<Workspace>,              // this refresh's load, or the last good one (Configuration)
    pub config_failure: Option<Box<ConfigError>>, // the load that failed when `workspace` is the last good one
    pub table: Vec<TableRow>,                   // the workspace root, product, harness, then declared standalones
    pub projects: Vec<Project>,                 // every loaded project entry, in merged order
    pub environments: Vec<Environment>,         // by ascending index
    pub tmux: Option<TmuxSetup>,                // None where the tmux provider is not active (Tmux)
    pub auto: DashboardLayout,                  // what Auto resolves to for this workspace (Layout resolution)
    pub failures: Vec<TargetFailure>,           // one per failed probe, in target order
}
/// What one probe of a target read. Absent: the location does not exist or is no repository; nothing was run.
pub(crate) enum Read<T> { Ok(T), Absent, Unreadable }
pub(crate) struct TableRow { pub name: String, pub state: Read<CheckoutRead> }
/// A workspace table row. ahead and behind are against the branch's tracking operand, as ws status's standalone row
/// counts them (status.md, Projects, standalones, workspace) and the reference's row does (RRR:325-344, whose
/// tracking_ahead is always 0); latest_commit is HEAD's subject, whatever `ahead` is.
pub(crate) struct CheckoutRead { pub branch: Option<String>, pub ahead: u64, pub behind: u64, pub dirty: u64,
    pub latest_commit: Option<String> }
pub(crate) struct Project { pub name: String, pub pinned: bool,
    pub source: Read<Probed> }                  // the source checkout at <root>/projects/<name>
pub(crate) struct Environment { pub name: String, pub state: EnvState,
    pub tmux: Option<TmuxState> }               // None where the tmux provider is not active
pub(crate) enum EnvState {
    /// The environment's directory exists and could not be listed.
    Unreadable,
    /// One cell per loaded project entry, in project order.
    Read { cells: Vec<Read<Probed>>, following: Following },
}
/// The branch of origin the environment follows and how many other distinct origin branches its worktrees follow.
pub(crate) struct Following { pub branch: Option<String>, pub others: usize }
// decision:workspace-dashboard/overview/reference-corrections (unknown is not stopped)
pub(crate) enum TmuxState { Running, Stopped, Unknown }
/// The tmux declarations a refresh names each environment's session from, or why they did not load. The overview
/// loads them each refresh; the worktree detail uses those of the workspace screen's first accepted overview
/// (detail-screens.md), as decision:workspace-dashboard/freshness-boundary keeps detail views as at launch.
pub(crate) type TmuxSetup = Arc<Result<Declarations, ProviderFailure>>;
/// A failed probe: the target it names ("alpha/api", "projects/api", "standalone/context", "alpha", "tmux"), the
/// repository it concerned, and its cause. The screen turns it into a history Failure (error-history.md).
pub(crate) struct TargetFailure { pub target: String, pub repository: Option<String>, pub cause: Cause }
/// A refresh with nothing new to show: the env index registry every environment needs could not be read.
pub(crate) struct RefreshFailure {
    pub config_failure: Option<Box<ConfigError>>,  // step 1's, as Overview.config_failure
    pub cause: Cause,
}

pub(crate) const TMUX_ANSWER: Duration = Duration::from_secs(2);   // reference-corrections; plugin.py:44-55

/// The refresh of the overview (Flow, Overview); the task of the workspace screen's Refresh work, under its root
/// (session-tracing.md, REFRESH_WORKSPACE).
pub(crate) fn overview(ports: &WorkerPorts<'_>, last_good: Arc<Workspace>) -> Result<Overview, RefreshFailure>;
/// One environment of `workspace`, read as the overview reads it; the worktree detail's refresh (detail-screens.md).
pub(crate) fn environment(ports: &WorkerPorts<'_>, workspace: &Workspace, name: &str, tmux: Option<&TmuxSetup>)
    -> (EnvState, Option<TmuxState>, Vec<TargetFailure>);
/// The targets of the workspace table, in table order, with nothing probed: the standalone detail resolves its
/// repository among them (detail-screens.md).
pub(crate) fn table_targets(files: &dyn ReadFiles, workspace: &Workspace) -> Vec<(String, PathBuf, String)>;
```

`Cause` is [error-history.md](./error-history.md)'s. `Outcome` ([runtime.md](./runtime.md), Work) gains
`Overview(Result<Overview, RefreshFailure>)`.

### What the library adds

```rust
// crates/core/src/status.rs — the worktree probe without Ports, as a worker holds no WriteFiles
pub(crate) fn probe_with(programs: &dyn RunPrograms, tracer: &dyn CommandTracer, repo: &str, path: &Path,
    main_branch: &str, pinned: bool) -> Result<Probed, GitFailure>;     // probe delegates to it, unchanged
/// The distinct origin branches the non-pinned worktrees follow, in project order of first appearance;
/// feature_branch becomes followed(..).first(), unchanged.
pub(crate) fn followed(worktrees: &[&Probed]) -> Vec<&str>;
/// The table probe; standalone's branch, dirty, and ahead and behind become a call to it, unchanged.
pub(crate) fn tracked(programs: &dyn RunPrograms, tracer: &dyn CommandTracer, name: &str, path: &Path)
    -> Result<(Option<String>, u64, u64, u64), GitFailure>;          // branch, dirty, ahead, behind
/// Was private; unchanged.
pub(crate) fn resolved_layout(configured: DashboardLayout, envs: usize, projects: usize) -> DashboardLayout;

// crates/core/src/environments.rs — present keeps its behaviour as a filter over candidates
pub(crate) struct Candidate { pub name: String, pub index: i64,
    pub listed: Result<bool, InternalError> }   // Ok(true): it holds a directory named as a loaded project entry
/// Each candidate of present whose <root>/<name> is a directory, by ascending index, none dropped for a failure.
pub(crate) fn candidates(files: &dyn ReadFiles, root: &Path, config: &WorkspaceConfig, registry: &[(String, i64)])
    -> Vec<Candidate>;

// crates/core/src/targets.rs — absence, the missing test, without its warning: was private
pub(crate) fn absence(files: &dyn ReadFiles, path: &Path) -> Option<Missing>;

// crates/core/src/repository_catalog.rs — list's implicit-repository rule, shared
/// product when <root>/product is a directory; harness when <root>/context/harness/.git exists
pub(crate) fn implicit(files: &dyn ReadFiles, root: &Path) -> Vec<(&'static str, PathBuf)>;

// crates/core/src/services.rs — the test configuration() applies, for one backend
pub(crate) fn configured(files: &dyn ReadFiles, root: &Path, backend: Backend) -> bool;  // Configuration::Current

// crates/core/src/services/tmux/client.rs
impl<'a> TmuxClient<'a> {
    /// A client for observation alone, with no Invocation; new delegates to it. Fails as new does without tmux.
    pub fn observer(programs: &'a dyn RunPrograms, host: &dyn ProviderHost, files: &dyn ReadFiles,
        root: &'a Path, snapshot: &ProcessEnv) -> Result<Self, ProviderFailure>;
    /// `-L winter has-session -t <name's exact target>`, the `=<name>:` form kill uses, killed after `timeout`:
    /// exit 0 -> true; exit 1 whose stderr is no_server's or "can't find session" -> false; any other ending is a
    /// ProviderFailure naming the call and its stderr, the timeout ending (programs.rs, is_timeout_ending) "tmux -L
    /// winter has-session gave no answer within <n> s". run_args takes the call's timeout; every other call passes
    /// None, as today.
    pub fn has_session(&self, name: &SessionName, timeout: Duration) -> Result<bool, ProviderFailure>;
}
/// session_name over a service prefix instead of an Invocation; session_name delegates to it, unchanged.
pub fn session_name_for(declarations: &Declarations, service_prefix: &str, scope: &str)
    -> Result<SessionName, ProviderFailure>;
```

### Architecture changes

```text
# context/architecture/structure.md of winter-workspace (runtime.md, Architecture changes)
dashboard/collect.rs  calls config_load (load), state_registry (read_in_order), environments (candidates),
                      targets (absence), repository_catalog (implicit), workspace_files (standalone_location), status
                      (probe_with, tracked, followed, resolved_layout), git (head_subject), fan_out, services
                      (configured), services::tmux::declarations (load, failure), and services::tmux::client
                      (TmuxClient::observer, has_session, session_name_for)
status.rs             gains probe_with, followed, tracked; resolved_layout becomes pub(crate)
environments.rs       gains Candidate and candidates
targets.rs            absence becomes pub(crate)
repository_catalog.rs gains implicit
services.rs           gains configured
services/tmux/client.rs  gains observer, has_session, session_name_for; run_args takes a timeout
```

## Flow

### Configuration

```text
# reference: DSS:89-124, TUI screens/workspace/screen.py:159-181; decision:workspace-dashboard/freshness-boundary,
# product:dashboard-freshness. A configuration that does not load at launch ends the command before the terminal
# opens (runtime.md, The session, step 3), so every refresh has a last good one: Session.launch at first
every refresh: config_load::load(ports.files, ports.start)
  Ok(workspace)   used; it becomes the screen's last good on acceptance
  Err(e)          last_good is used; Overview.config_failure = e; the refresh goes on and is accepted as any other
                  (it is not stale): the configuration last read well, probed afresh; a missing root falls back alike
```

### Overview

```text
# reference: WSS:361-413,433-480,504-555, ESS:81-189, RWR:51-94; engineering:dashboard-tolerant-collection
overview(ports, last_good)
 1  Configuration (above) -> workspace
 2  registry := state_registry::read_in_order(files, root); Err -> RefreshFailure { step 1's config failure, the
    cause }: every environment needs it
 3  targets, in order, none probed yet:
      table         the workspace root, named for its directory's file name; repository_catalog::implicit; then each
                    declared standalone at standalone_location(root, name, path), in merged order; main_branch is
                    the entry's common.main_branch, empty for the three implicit ones (table_targets)
      projects      each loaded project entry at <root>/projects/<name>
      environments  environments::candidates(files, root, config, &registry), keeping listed Ok(true) and Err;
                    Err -> Environment { state: Unreadable } and one TargetFailure { target: <env>, cause: Internal }
      worktrees     for each readable environment, each project entry at <root>/<env>/<name>
 4  one fan_out(STATUS_PROBES, ..) over every table row, source checkout, and worktree, one Group per path, plus one
    Group per environment for its tmux probe when the provider is active; at most 8 run at once across the refresh
    (engineering:bounded-fan-out). Each task reads ports.cancelled() first and, once it is true, returns without
    running git; the refresh then returns and its Done is dropped (runtime.md, Work, cancelled)
 5  each target, independently; a failure marks that target alone and adds one TargetFailure naming it:
      absence(files, path) is Some             Read::Absent, nothing run, no failure
      worktree       status::probe_with(programs, tracer, name, path, main_branch, pinned): Ok -> Read::Ok
      source         the same probe at the source checkout
      table row      status::tracked, then git::head_subject for latest_commit; Ok -> Read::Ok(CheckoutRead)
      Err(GitFailure::Repo(e))      Read::Unreadable; cause Repo(e)
      Err(GitFailure::Internal(e))  Read::Unreadable; cause Internal(e)     # git could not be started
 6  following, per readable environment: status::followed over its Read::Ok cells; branch = the first, others =
    len - 1 (0 when none); an unreadable or absent worktree follows nothing (RWR:141-179)
 7  Tmux (below), then Layout resolution (below)
 8  a fan_out task that panics: re-raised on the worker, it ends the session as runtime.md, Work, panics says
nothing is written; no Diagnostics record is made for a target: the screen shows each and the history keeps each
failure; the overview reads no `nested` state, as the reference's dashboard reads none
latest_commit is git's %s; the reference's first line of the message (RRR:330-341) differs only for a subject
wrapped over several lines, a text difference under decision:functional-parity
```

Registered deviation, `decision:workspace-dashboard/overview/reference-corrections`: a failed worktree is
`Read::Unreadable`, where the reference leaves it out of its environment (ESS:109-116) and the cell shows absent; a
failed table row is `Read::Unreadable`, where the reference drops the row (WSS:530-555); a failed source checkout is
`Read::Unreadable`, where the reference shows it clean (WSS:504-528); each is a `TargetFailure`, where the reference
logs table and source failures to its log file alone.

Registered deviation, `decision:reference-crashes`: an environment directory that cannot be listed, and a git that
cannot be started, end the reference's refresh worker with an unhandled exception (RWR:87, `candidate.iterdir()` raising
`OSError`; TUI screens/workspace/screen.py:165-181 catches only `RepoError` and `ConfigError`). Here that environment,
or that target, is left as `Unreadable`, its failure names it in the history, and the refresh goes on.

Registered deviation, `decision:workspace-dashboard/overview/reference-corrections`: a worktree, standalone, or implicit
repository whose location does not exist or is no repository is `Read::Absent`, where the reference reads it as a clean
row of zeros (RRR:272-276,349-351,528-529,565-566). A source checkout read `Read::Absent` shows nothing, as `ws status`
reads it as zeros.

### Environment

```text
# reference: TUI screens/worktree_detail/screen.py:100-143; used by the worktree detail's refresh
environment(ports, workspace, name, tmux): steps 3 to 7 of Overview for that environment alone: its worktrees (or
Unreadable, with its TargetFailure, when <root>/<name> cannot be listed), its following, and, when tmux is Some, its
session state by Tmux's observer and probe over that setup; no table, no source checkouts, no Configuration step, and no
declarations load: the caller passes the configuration and the setup it holds
```

### Tmux

```text
# reference: plugin.py:35-57; decision:workspace-dashboard/contribution-scope (native badge),
# decision:workspace-dashboard/overview/reference-corrections (unknown, the provider's session name, exact match)
active    services::configured(files, root, Backend::Tmux); false -> Overview.tmux and every Environment.tmux are
          None, and no call is made
setup     once per refresh, before the fan_out: declarations::load(files, root, d), d a Diagnostics over io::sink,
          whose warnings are `winter service`'s to give; Err(e) -> Err(e.failure(root)), the failure the provider
          answers for that error; then TmuxClient::observer(programs, host, files, root, ports.env)
probe     per environment, on its own fan_out task:
  1  the declarations did not load, or the observer failed: Unknown
  2  name := session_name_for(&declarations, &config.service_prefix, env): the provider's session name
     ([sessions-and-launch.md](../../../../delivered/running-environments/provider-tmux/spec/sessions-and-launch.md),
     Session name); Err -> Unknown
  3  client.has_session(&name, TMUX_ANSWER): true -> Running; false -> Stopped; Err -> Unknown
failures  a setup failure is one TargetFailure { target: "tmux", cause: Tmux(failure) }; a failure of 2 or 3 is one
          TargetFailure { target: "<env>/tmux", cause: Tmux(failure) }: tmux not on PATH or not startable, a
          declaration file that does not load, no session prefix, an exit other than the session being absent, no
          answer in 2 s
```

Registered deviation, `decision:workspace-dashboard/overview/reference-corrections`: the reference shows a session it
cannot probe as stopped (plugin.py:54-56); it names the session `<service_prefix>-<env>` without the tmux declarations
and gives `has-session` that bare target, which tmux matches as a prefix when no session has the name exactly
(plugin.py:42-49), so `alpha` can match `alpha2`. Here the name is the provider's, a declaration file that does not load
is a further cause of unknown, and the target matches exactly.

### Layout resolution

```text
# reference: config/models.py:147-176, TUI screens/workspace/feature_worktrees.py:69-79;
# product:dashboard-layout-navigation
Overview.auto := status::resolved_layout(DashboardLayout::Auto, environments.len(), config.project_repositories.len())
the function that fills ws status's Snapshot.dashboard: every environment row and every loaded project entry are
counted, so the overview and `ws status --json` name the same resolved layout for one workspace
```
