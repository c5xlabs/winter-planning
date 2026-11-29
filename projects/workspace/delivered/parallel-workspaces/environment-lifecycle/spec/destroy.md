# Environment teardown

The `ws destroy` command: selecting environments, refusing those whose work would be lost, previewing, and tearing each
down in a fixed order: nested children, provision teardown, service stop, destroy hooks, worktree removal, directory
removal, the self-exclude block, and the index. Its options are the `ws destroy` row of
[command-surface.md](../../../../delivered/parallel-workspaces/component-runtime/spec/command-surface.md), Commands, and
its pattern shape that file's env-level shape; shape C and the no-match line are those of
[output-formats.md](../../../../delivered/parallel-workspaces/component-runtime/spec/output-formats.md); the prompt is
the confirmation of [runtime.md](../../../../delivered/parallel-workspaces/component-runtime/spec/runtime.md),
Confirmation, under the thresholds of
[results-and-exit-codes.md](../../../../delivered/parallel-workspaces/component-runtime/spec/results-and-exit-codes.md),
Interrupts and prompts. Events are the `InitEvent`s of
[reconciliation.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/reconciliation.md), Events and
text. Names pass [env-names.md](./env-names.md); selection is `reach` with `EnvRule::Named` of
[env-selection.md](./env-selection.md); targets run one at a time, as `engineering:bounded-fan-out` binds a command that
removes files; the release is [allocation.md](./allocation.md)'s. Reference locations are paths under
`tools/winter-cli/src/winter_cli/` of `winter-workspace` at `127cdf2`. Message wording is the binary's own
(`decision:functional-parity`).

## System

```text
commands/ws/destroy.rs ──► env_destroy::run(ports, host, interrupts, env, diagnostics, start, patterns, options,
                             confirm, sink)
                             the command file's one domain call (context/architecture/changes.md, A command)
                             ├─ the load, the name rule, the registry read, select
                             ├─ confirm, the command file's closure over confirm.rs, when Selection, step 7, prompts
                             └─ destroy(ports, env, diagnostics, workspace, name, options, dispatch, index, sink)
                                for each selected env, serially, every one attempted
```

Phases that other epics own, at the position the per-target order below gives them:

| Phase                                                    | Position   | Owner                                              |
| -------------------------------------------------------- | ---------- | -------------------------------------------------- |
| Child audit, child losses, child preview, child teardown | 3, 4, 5, 6 | `epic:parallel-workspaces/nested-workspaces`       |
| Provision teardown run and its dry-run plan              | 5, 7       | `epic:running-environments/resource-provisioning`  |
| Service stop                                             | 8          | `epic:running-environments/resource-provisioning`  |
| `on_env_destroy` hooks, run as invocation-contract.md    | 9          | `epic:agent-ready-operation/executable-extensions` |

The options those phases read are registered by their owners, each adding its field to `Options`; this epic registers
`--force`, `--dry-run`, and `--json` alone:

| Option                    | Registered by, with its `Options` field                                         | Also read by                                                                                                                                    |
| ------------------------- | ------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| `--strict`                | `epic:running-environments/resource-provisioning`, `Options.strict`             | `epic:agent-ready-operation/executable-extensions`, `on_env_destroy` hooks; `epic:parallel-workspaces/nested-workspaces`, forwarded to children |
| `--no-provision-teardown` | `epic:running-environments/resource-provisioning`, `Options.provision_teardown` | `epic:parallel-workspaces/nested-workspaces`, forwarded to children                                                                             |

Until an option's owner lands, a destroy behaves as one without that option: no `--strict`, and provision teardown on.
The owner that adds a field also sets the matching field of `Forwarded` (teardown.md, Forwarded) from it.

The nested phases are [teardown.md](../../../../work/parallel-workspaces/nested-workspaces/spec/teardown.md);
invocation-contract.md is
[../../../agent-ready-operation/executable-extensions/spec/invocation-contract.md](../../../../work/agent-ready-operation/executable-extensions/spec/invocation-contract.md).

## Domain

```rust
// crates/core/src/env_destroy.rs — product:destroy-environments, product:environment-recovery
// decision:parallel-workspaces/environment-lifecycle/teardown-policy
#[derive(Clone, Copy)]
pub struct Options { pub force: bool, pub dry_run: bool }   // the owners of System's options add their fields
// The command file's entry: Selection, steps 1-8, from the start path, as the built locations::list and pins::repin
// take it. confirm is called with the names, in order, exactly when step 7 prompts; the command file builds it over
// confirm.rs (runtime.md, Confirmation), writing the "This will destroy" line and asking "Continue?". Its Err is the
// ending: run answers Ran(RunEnd::Stopped(it)) with no target attempted, as a sink's Err is handed back
pub(crate) fn run(ports: &Ports<'_>, host: &dyn ProviderHost, interrupts: &Interrupts, env: &ProcessEnv,
    diagnostics: &mut Diagnostics<'_>, start: &Path, patterns: &[String], options: Options,
    confirm: &mut dyn FnMut(&[String]) -> Result<(), Termination>, sink: &mut InitSink<'_>)
    -> Result<Destroyed, DestroyError>;
// host and interrupts: the command file passes cx.host and cx.interrupts; with ports, env, the loaded Workspace, and
// the list one services::builtin() call answered, they build destroy's DispatchPorts (Service stop). They are added
// by epic:running-environments/resource-provisioning with the first of Provision teardown and Service stop
pub(crate) enum Destroyed {
    NoMatch { line: String },   // Selection, step 6: the no-match line, built here; the command file writes it
    Ran(RunEnd),   // Completed { success: every target succeeded }, or Stopped(the ending of confirm or the sink)
}
// the failures before any prompt; the command file maps Config -> Termination::Config, EnvName ->
// Termination::Command(CommandError::EnvName), Selection -> Termination::Command(CommandError::Selection), Internal ->
// Termination::Internal, each box as it is; reach's ReachError::Internal is Internal
pub(crate) enum DestroyError {
    Config(Box<ConfigError>), EnvName(EnvNameError), Selection(SelectionError), Internal(Box<InternalError>),
}
pub(crate) fn select(ports: &Ports<'_>, workspace: &Workspace, registry: &[(String, i64)], patterns: &[String])
    -> Result<Vec<String>, DestroyError>;   // Selection, steps 2, 3, and 5; run reads the registry, step 4
// RunEnd is that of pins/repin.rs, already re-exported at the crate root, as reconciliation.md's reconcile answers it
pub fn destroy(ports: &Ports<'_>, env: &ProcessEnv, diagnostics: &mut Diagnostics<'_>, workspace: &Workspace,
    name: &str, options: Options, dispatch: &DispatchPorts<'_>, index: &Result<ProviderIndex<'_>, DispatchError>,
    sink: &mut InitSink<'_>) -> RunEnd;
    // index: built once per invocation by run, Service stop, index; read by Service stop alone
    // dispatch: provider-contract.md's DispatchPorts, built once by run from its ports, host, interrupts, and env, the
    // loaded Workspace, and the list one services::builtin() call answered, and handed to every target; read by
    // Provision teardown and Service stop alone. Both dispatch and index are added by
    // epic:running-environments/resource-provisioning with the first of those phases (System); until then destroy
    // takes neither
    // Completed { success } of the target; Stopped(the sink's ending) for a sink that cannot write; it has no failure
    // of its own: every other fault is an event of the target

// what the env directory holds, read once before any effect; engineering:teardown-evidence-completeness
pub struct Inventory {
    // the projects whose <root>/<env>/<name> passes owned (Per target, step 2), in merged order
    pub declared: Vec<(ProjectRepository, PathBuf)>,
}

// crates/core/src/files.rs — WriteFiles gains; OsFiles implements it with std::fs::remove_dir
fn remove_empty_dir(&self, path: &Path) -> io::Result<()>;   // fails, removing nothing, unless the directory is empty
```

```rust
// crates/core/src/bootstrap.rs — Action gains; location, detail, and text
WorktreeRemoved,              // "worktree_removed"   <root>/<env>/<repo>; ""
                              //   "[<repo>] worktree removed at <location>"
EnvRemoved,                   // "env_removed"        <root>/<env>; ""      "[<env>] env directory removed at <location>"
WouldRemoveWorktree,          // "would_remove_worktree"  <root>/<env>/<repo>; ""
                              //   "[<repo>] would remove worktree at <location>"
WouldRemoveEnv,               // "would_remove_env"   <root>/<env>; ""      "[<env>] would remove env directory at <location>"
WouldKeepEnv,                 // "would_keep_env"     <root>/<env>; the leftover entry names, sorted, joined ", "
                              //   "[<env>] would keep <location>, which would still hold: <detail>"
                              //   registered deviation, below
WouldRemoveWorkspaceExclude,  // "would_remove_workspace_exclude"  the exclude file; "/<env>/"
                              //   "[<env>] would strip workspace exclude block: <detail>"
EnvMissing,                   // "env_missing"        <root>/<env>; "index <i> released" | "index <i> would be released"
                              //   "[<env>] env directory already gone: <detail>"   # registered deviation, below
EnvKept,                      // "env_kept"           <root>/<env>; the leftover entry names, sorted, joined ", "
                              //   stderr "[<env>] warning: kept <location>, which still holds: <detail>"
                              //   registered deviation, below
// the workspace_excludes_updated action of reconciliation.md carries the strip: repo <env>, detail "removed /<env>/"
// provision teardown actions: Provision teardown below

// crates/core/src/termination.rs — RepoMessage gains
EnvDirectoryMissing { name, path },                  // "env directory not found at <path>"
Dirty { env, entries: Vec<String> },                 // "refusing to destroy — dirty worktrees: <entries>. Re-run with
                                                     //  --force to bypass."
InventoryUnreadable { env, path, cause },            // the env directory could not be listed
StrictAbort { env, phase: StrictPhase },             // "aborting destroy — <phase> failed and --strict was set"
WorktreesKept { env, failed: Vec<String> },          // "keeping <root>/<env> and its index: <failed> could not be
                                                     //  removed"                                    # registered deviation
ProvisionTeardown { env, stage: String, cause: ProvisionCause },
pub enum StrictPhase { ProvisionTeardown, Hook }   // "provision teardown", "on_env_destroy hook"
pub enum ProvisionCause { Config(String), Status { status: String, stop: Option<String> } }
    // "config error: <text>", "failed with status '<status>'", then ": <stop>" when stop is Some
// GitOperation gains WorktreeRemove
```

Visibility: `Options`, `Inventory`, and `destroy` are `pub` inside their private module and re-exported by name from
`lib.rs`, on a `pub use` line of their own, with every type their signatures name (`context/architecture/changes.md`, A
domain module, of `winter-workspace`), so the slice that lands each tests it before a command calls it
(`context/standards/testing.md`) and the gate finds nothing unused without an `allow` (`context/standards/rust.md`).
`worktree_remove` is `pub` and re-exported on the `pub use git::` line, as the built operations of `git.rs` are.
Everything else here stays `pub(crate)`: `run`, `Destroyed`, `DestroyError`, and `select` land with the command that
calls them.

## Interfaces

### Selection

```text
# decision:parallel-workspaces/target-selection, product:target-patterns
# reference: modules/workspace/handlers/destroy_handler.py:51-100, modules/workspace/pattern_match.py:48-68
steps 1-8 are run's; order, before any prompt, git call, or write
  1. root discovery and the load; a failure is DestroyError::Config, exit 1
  2. the env-level pattern shape (command-surface.md); a refusal is DestroyError::Selection, exit 1
  3. env_name::check(each literal), argument order (env-names.md); a refusal is DestroyError::EnvName, exit 1
  4. the registry read (lock-and-state.md); a refusal is DestroyError::Config, exit 1
  5. select:
     env_selection::reach(files, root, config, registry, PATTERNS, EnvRule::Named) (env-selection.md):
     literal   a PATTERN with none of * ? [; the first, in pattern order, that names no environment ->
               SelectionError::UnknownEnv, exit 1, nothing done
               # decision:parallel-workspaces/environment-lifecycle/discovery-authority: a directory or a record
               # registered deviation: the reference prompts, then fails that target with "env directory not found"
     glob      the environments present (location-listing.md) whose name matches; env_name::check of each match
               (env-names.md)
     names     the literals sorted by code point, then the glob matches not among them, sorted, without repeats
  6. no names (only globs were given, and none matched): Destroyed::NoMatch { line }, line the text
     "No environments matched: <patterns joined by ' '>", which run builds, so the command file holds no such
     literal (COMMAND_FILE_NAMES of winter-workspace's crates/dev/src/architecture.rs); the command file writes
     line on stdout, also under --json; exit 0 (output-formats.md, JSON-mode departures)
  7. prompt when more than one PATTERN was given or any PATTERN is a glob, unless --force or --dry-run: confirm(names),
     whose closure writes "This will destroy <n> environment(s): <names joined ', '>", then confirm("Continue?");
     declined or end of input -> Termination::Aborted, exit 1, nothing done
     # decision:parallel-workspaces/destructive-approval
  8. destroy(name) for each name, in order, one at a time; every one attempted whatever an earlier one reported
     # decision:parallel-workspaces/partial-execution: attempt all, exit 1; target_started and target_completed
     # name each completed and failed target, and a stop on an unwritable stdout leaves the rest unattempted
  exit 1 when any destroy completed without success; else 0; a Stopped destroy ends the invocation with its ending,
  and the rest are not attempted
lock-and-state.md = ../../../../delivered/parallel-workspaces/workspace-configuration/spec/lock-and-state.md
location-listing.md = ../../../../delivered/parallel-workspaces/repository-catalog/spec/location-listing.md
```

### Per target

```text
# reference: modules/workspace/destroy_service.py:192-429
# one --force approves every bypass below and passes git's own --force (decision:parallel-workspaces/destructive-approval)
destroy(name)
  TargetStarted name
  1. directory    d := <root>/<name>
                  d is not a directory:
                    the registry records i for name:
                      --dry-run -> RepoAction EnvMissing "index <i> would be released"; TargetCompleted true
                      else      -> the strip of step 13, then release (allocation.md); RepoAction EnvMissing
                                   "index <i> released"; TargetCompleted true, or false when the strip or release
                                   failed            # registered deviation: the reference fails, exit 1, and the
                                                     # slot can never be released (destroy_service.py:203-208)
                    not recorded -> RepoError EnvDirectoryMissing; TargetCompleted false   # gone since selection
                  resolve(d) != resolve(root)/<name> -> RepoError UnsafeLocation (reconciliation.md) "outside the
                    workspace"; TargetCompleted false; nothing below runs   # engineering:worktree-effect-confinement
                    # registered deviation: decision:parallel-workspaces/environment-lifecycle/location-confinement; the
                    # reference removes the worktrees, then fails at its rmtree of the link
  2. inventory    entries(d); an io::Error -> RepoError InventoryUnreadable; TargetCompleted false
                  declared   each project, merged order, whose p := <d>/<name> passes owned(p)
                             a project with nothing there: a warning naming p, and the project is skipped
                             (product:target-patterns)
                             a project whose p is there and fails owned(p): a warning "<p> is not a worktree of
                             <source>: kept", and p is a leftover, kept and listed at step 12
                  owned(p)   p is no symbolic link; source := <root>/projects/<name> is a directory;
                             common_dir(p) == common_dir(source) (init.md, Git operations); and resolve(p) is a path
                             of worktree_list(source) (init.md)
                             a GitFailure of common_dir(p) -> p fails owned: it is no repository of its own
                             a GitFailure of common_dir(source) or worktree_list(source) -> RepoError, TargetCompleted
                             false, nothing below runs   # a failed check never reads as safe to remove
                             # engineering:worktree-effect-confinement; registered deviation:
                             # decision:parallel-workspaces/environment-lifecycle/location-confinement; the reference
                             # declares any directory there, links followed, and rmtrees it when the source checkout
                             # is absent (destroy_service.py). A plain directory there reads the workspace
                             # repository's common dir, and a clone its own, so neither is declared
  3. nested audit                       teardown.md, phase 0
  4. dirty        unless --force: entries := the name of each declared (repo, p) with git::clean(p) false, then
                  the child entries of teardown.md, phase 1
                  # git::clean reads every git failure as dirty, so a failed check never reads as nothing at risk
                  # (engineering:teardown-evidence-completeness)
                  any dirty entry -> RepoError Dirty; any unpushed child entry -> teardown.md's refusal
                  either -> TargetCompleted false; nothing below runs
  5. --dry-run    child preview (teardown.md); then the provision plan (Provision teardown, unless
                  --no-provision-teardown); then WouldRemoveWorktree per declared; then leftovers := entries(d)
                  less the declared locations: none -> WouldRemoveEnv d, else WouldKeepEnv d naming them, as step 12
                  would (teardown-policy; registered deviation: the reference always previews the removal); then
                  locate (managed-content.md): a GitFailure -> RepoError "workspace exclude — <cause>", the preview
                  fails; a file whose lines hold Markers::exclude("winter-dir/<name>").begin ->
                  WouldRemoveWorkspaceExclude
                  TargetCompleted, true unless a preview step failed; stop
                  # the preview runs no teardown command and writes nothing; service stop, hooks, and the index are not listed
                  # (product:destroy-environments)
  6. children     teardown.md, phases 2 and 3; a failure keeps the env as teardown.md gives
  7. provision    unless --no-provision-teardown: Provision teardown below
                  a failure with --strict -> RepoError StrictAbort(ProvisionTeardown); TargetCompleted false; stop
                  a failure without --strict -> remembered; the target fails at the end; teardown goes on
  8. services     Service stop below; a provider that fails to stop is a warning, never a failure of the target,
                  with or without --strict
  9. hooks        on_env_destroy of every extension, invocation-contract.md's order, cwd d
                  a failure with --strict -> RepoError StrictAbort(Hook); TargetCompleted false; stop
                  a failure without --strict -> remembered; the target fails at the end; teardown goes on
                  # registered deviation: the reference exits 0 on a non-strict hook failure (destroy_service.py:384-401)
 10. worktrees    each declared (repo, p), in merged order, one at a time:
                    owned(p) of step 2 again, immediately before the removal; failing -> RepoError NotAWorktreeOf
                      (init.md), failed, p not removed
                      # p replaced since step 2 (engineering:worktree-effect-confinement)
                    worktree_remove(source, p, --force) ; a GitFailure -> RepoError, failed
                      -> RepoAction WorktreeRemoved ""
                    # nothing but git worktree remove deletes a declared worktree; Workspace runs no rmtree of its own
 11. kept         any worktree failed -> RepoError WorktreesKept naming them; TargetCompleted false; stop: d, the
                  self-exclude block, and the index stay      # teardown-policy; registered deviation: the reference
                                                              # removes d and releases the index (destroy_service.py:403-421)
 12. directory    entries(d) after the removals; an io::Error -> RepoError "removing env directory — <cause>", the
                  target fails, and steps 13 and 14 still run
                  empty     -> remove_empty_dir(d) -> RepoAction EnvRemoved; an io::Error, an entry having appeared
                               since included -> RepoError "removing env directory — <cause>", the target fails, and
                               steps 13 and 14 still run
                  not empty -> RepoAction EnvKept naming every entry; d and all it holds stay, whatever --force; the
                               target does not fail for it
                  # decision:parallel-workspaces/environment-lifecycle/teardown-policy: Winter never deletes what it did
                  # not create; registered deviation: the reference removes d with all it holds (destroy_service.py:523-532)
 13. self-exclude locate; NotARepository or no file -> nothing; a GitFailure -> RepoError "workspace exclude — <cause>"
                  update(file): strip(content, Markers::exclude("winter-dir/<name>")); unchanged -> no write, no event
                  changed -> RepoAction repo name, location file, WorkspaceExcludesUpdated, "removed /<name>/"
                  an io::Error -> RepoError "<file> — <cause>"
                  a failure fails the target; step 14 still runs
 14. index        release(name) (allocation.md); a ConfigError -> RepoError naming the file, the target fails
                  # the worktrees are gone, so the environment no longer exists and its slot is reusable, also when
                  # step 12 kept leftovers: decision:parallel-workspaces/environment-lifecycle/teardown-policy
  TargetCompleted name, success: no RepoError was emitted for the target and nothing was remembered as failed
git
  worktree_remove(source, p, force)   worktree remove [--force] <p>     cwd source; --force exactly when --force was given
interrupt
  SIGINT ends the invocation as runtime.md, Interrupts and signals, gives; a re-run finds what remains: removed
  worktrees are no longer declared on disk, and a directory already gone releases its index at step 1
  (product:environment-recovery)
```

### Service stop

```text
# product:running-environments/resource-provisioning/destroy-stops-services; the stop itself is
# service-orchestration's
# registered deviation, decision:builtin-service-providers: the reference stops services only through each provider
# extension's on_env_destroy hook; here the built-in dispatch stops them, and its services_stopped and
# service_state_removed events, which the reference has not, report it
ports      destroy's `dispatch` (Domain): the DispatchPorts env_destroy::run built once, its providers the list one
           services::builtin() call answered (provider-contract.md, Provider set)
index      env_destroy::run builds it once per ws destroy, before the first target: services::active(dispatch), then
           declared_index(dispatch, diagnostics, active, ReadDeclared::WhenSeveral) (provider-contract.md, Ownership),
           which reads `declared` only when several providers are active and writes its failed-declared warning
           once; an Err of services::active, RemovedLayout, is kept as the index's Err; every target gets
           the same one
           Err(e) -> the DispatchError warning below, no call, and no state removed, for every target
call       services::dispatch(dispatch, diagnostics, &index, Verb::Down, [<env>]) with the Ok index
           (provider-contract.md, Dispatch), before any worktree is removed; workspace-scope services are never selected; which Fan-out behaviours apply here is
           that section's table
           NoProvider or NoCell -> nothing, and no failure
unrecorded an env selected by its directory alone (Selection, step 5) has no identity: compute(Observe) answers
           UnknownScope (scope-identity.md). Its calls are still made, with WINTER_ENV=<env>,
           WINTER_WORKSPACE_PORT_BASE, and WINTER_SERVICE_PREFIX alone, as Observe's Degraded carries the managed
           variables, and one warning names the env and says its index and port base are unknown; dispatch writes
           that warning (provider-contract.md, Fan-out), and env_destroy writes none of its own
           registered deviation, decision:running-environments/scope-environment/incomplete-launch-refusal: the
           reference stops them through each provider's on_env_destroy hook with an index build_env_trio derives
           from the name (modules/workspace/env_index.py:141-147); here no index is derived, so WINTER_ENV_INDEX and
           WINTER_PORT_BASE are absent, and a provider that needs them fails that cell, a stop warning below
           DispatchError -> one warning on stderr, "stopping services — service-<backend>: <message>" (both
           providers, joined by ", ", for a Collision), the message naming the paths or the service; no state is
           removed
events     each CellOutcome Ok -> RepoAction repo <env>, location <provider>, "services_stopped", ""
failure    each CellOutcome Failed or Scope -> one warning on stderr, "stopping services — <provider>: <message>";
           every cell is still called (Verb::Down), so no NotMade occurs
           a warning fails nothing: the target's success and --strict are unaffected, and teardown goes on, as the
           reference's provider on_env_destroy hooks end in `|| true`, so a failed stop never failed its hook
           # a provider whose `declared` failed has cells here: registered deviation,
           # decision:running-environments/service-orchestration/failed-load-ownership
interrupt  not deferred in ws destroy: SIGINT ends the invocation as Per target, interrupt, gives
state      after dispatch returned Ran: for each provider services::active(dispatch) answers that had a cell for <env>
           and whose every call returned Ok, each path of its `env_state(root, <env>)` that exists is removed whole -> RepoAction repo <env>,
           location the path, "service_state_removed", ""; then <d>/.winter is removed when it is empty
           a provider with a failed call, or with no cell, keeps its state, so its logs remain to diagnose the warning
           an io::Error -> RepoError "removing service state — <cause>"; the target fails; teardown goes on
           # Winter created these directories, so teardown-policy's "never deletes what it did not create" keeps
           # nothing here; the reference removed them with d (destroy_service.py:523-532)
```

provider-contract.md is
[../../../running-environments/service-orchestration/spec/provider-contract.md](../../../../work/running-environments/service-orchestration/spec/provider-contract.md),
and scope-identity.md
[../../../running-environments/scope-environment/spec/scope-identity.md](../../../../work/running-environments/scope-environment/spec/scope-identity.md).

### Provision teardown

```text
# reference: modules/workspace/destroy_service.py:32-139,431-466
# the run itself is resource-provisioning's (teardown.md)
stages     "data", then "resource", each the provision run with action destroy, no seed, no service check
registry   step 7, and step 5 under --dry-run, reads state_registry::read (lock-and-state.md) once for the target and
           hands it to provision::teardown (teardown.md); an Err is, not under --dry-run, one RepoError
           ProvisionTeardown Config with the cause for data and one for resource, teardown is not called, and the
           failure is a provision teardown failure (Per target, step 7: StrictAbort with --strict, else remembered);
           under --dry-run it is one warning on stderr naming the cause, no provision plan is written, and the
           preview does not fail for it, as no StageEnd fails it
workspace  workspace-scope handlers are never run; each one a stage selects gives one handler warning naming it
           registered deviation, decision:running-environments/resource-provisioning/shared-cleanup-policy: the
           reference runs them with the env's (destroy_service.py:467-511), so destroying one environment destroyed
           what every other environment shares
events     the first stage's start -> RepoAction repo <env>, location <env>, "provision_teardown_started",
                                      detail "data → resource"
           a stage's start         -> RepoAction repo <env>, location <stage>, "provision_subtarget_started", ""
           a stage with no handler -> RepoAction repo <env>, location <stage>, "provision_no_handlers", ""
           a handler's result      -> RepoAction repo <env>, location "<source>/<stage>[<scope>]",
                                      "provision_handler_done", detail the handler's action
           a handler's warning     -> RepoAction, same location, "provision_handler_warn", detail the warning
           a command               -> CmdStarted, CmdOutputLine, CmdCompleted, label and command as the run gives;
                                      an execution error -> RepoError with that label
           --dry-run, per handler  -> RepoAction, same location, "would_provision_teardown",
                                      detail "<action>: <commands joined ' && '>"
           after both stages       -> RepoAction repo <env>, location <env>, "provision_teardown_finished",
                                      detail "ok" or "error"; under --dry-run always "ok"
failure    not under --dry-run: there no StageEnd writes a RepoError or fails the target, and step 5's preview counts
           only its own steps, as the reference ignores the preview's result (destroy_service.py:280-292)
           a stage whose configuration cannot be loaded -> RepoError ProvisionTeardown Config; the next stage still runs
           a stage whose status is not "ok" -> RepoError ProvisionTeardown Status, with StageEnd's status and stop
           (teardown.md), so the cause of a stage that stopped early is kept, as the reference's message kept it
           (destroy_service.py:495-498); the env's scope environment failing to compute is such a stop
           (provision-declarations.md, Launch, identity)
text       every provision_* and would_provision_teardown action: "[<repo>] <action> <detail>", trimmed, as
           reconciliation.md's text of an action it does not list
```

teardown.md is
[../../../running-environments/resource-provisioning/spec/teardown.md](../../../../work/running-environments/resource-provisioning/spec/teardown.md)
and provision-declarations.md
[../../../running-environments/resource-provisioning/spec/provision-declarations.md](../../../../work/running-environments/resource-provisioning/spec/provision-declarations.md).

## Data

```text
removed by a completed target              each declared worktree; <root>/<env> when nothing else is left in it;
                                           the "winter-dir/<env>" exclude block; the env's entry in .winter/state.toml
kept, and listed as env_kept               every other entry of <root>/<env>: files, clones, worktrees, residue
kept                                       each project's <env> branch in its source checkout (git worktree remove
                                           keeps branches); the stash list and history of the shared store
not changed                                sibling environments, projects/, standalones, workspace-scope services
```
