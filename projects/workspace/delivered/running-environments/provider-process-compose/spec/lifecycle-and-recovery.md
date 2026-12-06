# Lifecycle and recovery

The provider's `up`, `down`, and `restart`: dependency selection, fresh start and live update, the startup wait, stale
instance recovery, session reaping, and the destroy integration. Scopes, the lock, the supervisor calls, and
classification are [instances.md](./instances.md); the project file is [supervisor-config.md](./supervisor-config.md);
the dispatch that calls these actions, one `Target` each, is
[provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md),
Fan-out and Restart routing. Reference locations are paths under `src/process_compose_orchestrator/` of the
`winter-service-process-compose` repository at `7e80304`. None of these actions defers interrupts
([runtime.md](../../../../delivered/parallel-workspaces/component-runtime/spec/runtime.md), Interrupts and signals): a
SIGINT ends the invocation where it lands, the daemon, in a session of its own, keeps running, and the lock is released
with the process.

## Interfaces

### Selection

```text
# product:process-compose-launch, product:precise-service-selection
# reference: modules/instance/lifecycle_service.py:294-306, core/patterns.py
glob        Target.service as a case-sensitive glob (fnmatchcase), "*" when absent
up          against the scope's declared services: the matches, then the transitive closure over depends_on
            (every item is a same-scope name, declarations.md); no match -> PcFailure::NoMatch
down, restart with a service segment
            against the scope's declared services (provider-contract.md, Selection): resolved := the declared names
            the glob matches; then only those the scope's own Live instance lists are acted on; never another
            scope's instance, never a prefix match
whole-scope down (no service segment, or "*")
            the whole instance, so a process still running after it was undeclared is stopped too; no declaration
            is read
registered deviation, decision:running-environments/provider-process-compose/reference-corrections
(product:precise-service-selection): the reference matches a pattern down or
restart against the instance's processes, declared or not, and reads no declaration (lifecycle_service.py:138,154);
here an undeclared process is reached only by a whole-scope down, and a declaration file that fails to load fails a
pattern down or restart with PcFailure::Declarations
```

### Up

```text
# product:process-compose-instances, product:process-compose-launch, engineering:process-compose-native-control
# reference: modules/instance/lifecycle_service.py:83-112, cli.py:109-121
up(call, target, env, budget):
 1  scope := PcScope::of(root, target.scope); scope root not a directory -> PcFailure::MissingRoot; nothing created
 2  load(call.files, root, call.diagnostics) (declarations.md); Err -> PcFailure::Declarations
 3  the scope's list is empty -> one warning: the scope declares no services; Ok, no call made
 4  presence check (instances.md, Supervisor calls); then Version gate
 5  selected := Selection
 6  socket := socket_path(scope)
 7  take the lock (instances.md, Lock)
 8  inspect(scope, socket, sup):
      Stale     -> Recover; then as Absent
      Malformed -> PcFailure::Malformed
 9  host.create_dir(<state>/logs): one level; NotFound -> PcFailure::MissingRoot; another io::Error -> PcFailure::Io
10  Absent -> Fresh start; Live -> Live update
11  Startup wait
any failure ends the action at once; nothing done before it is undone (provider-contract.md, Fan-out)
```

```text
# Fresh start; reference: lifecycle_service.py:171-189
render(enabled: {}) and replace config.json       # every process defined, none started
remove state.json                                  # an Absent instance's old sid (left when the daemon ended
                                                   # itself) never survives into the new instance's evidence
Launch (instances.md)
Daemon identity (instances.md)
Waves(selected, enabled: {})
```

```text
# Live update; reference: lifecycle_service.py:191-205
running  := the instance's processes whose status is not Completed, Error, Skipped, or Disabled
Waves(selected - running, enabled: running)       # a running service stays enabled whether selected or not
list again; a failed or Malformed list reads as no process, so nothing is started (lifecycle_service.py:201)
for each wave of Waves-order over all of selected, names sorted within a wave:
    status Completed, Error, Skipped, or Disabled -> start <name>
```

```text
# Waves; reference: lifecycle_service.py:207-247
waves(names)  names grouped by dependency depth counted within names only: depth 0 has no dependency in names;
              each wave depends only on earlier waves
# all-disabled launch, then one dependency level per update: 1.122.0's update starts a newly enabled process at once
# when none of its dependencies is registered yet, and its first update after a launch restarts every process
Waves(to_enable, enabled):
    for each wave of waves(to_enable), or one empty wave when to_enable is empty:
        enabled := enabled ∪ wave; render(enabled) and replace config.json; update
the empty wave still applies the file, so an up with nothing new to start re-applies changed definitions
```

### Version gate

```text
# decision:running-environments/provider-process-compose/supervisor-compatibility,
# engineering:process-compose-native-control
# registered deviation under the decision: the reference checks the version in doctor alone (workflow/doctor.sh)
version     `process-compose version` (instances.md, Supervisor calls, CallEnvironment::Base), read as doctor reads it
            (diagnostics.md, Checks)
no version line          -> PcFailure::VersionUnreadable; no other supervisor call is made
older than 1.122.0       -> PcFailure::VersionTooOld naming the found version and 1.122.0; no other call is made
1.122.0 or newer         -> up goes on
only up checks: down, status, restart, and logs run against whatever version is installed, so an older binary can
still stop and inspect what it finds
```

### Update effects

```text
# product:process-compose-instances; process-compose 1.122.0 `project update`, as observed;
# decision:running-environments/provider-process-compose/supervisor-compatibility
unchanged definition (supervisor-config.md, Definition identity)    pid and start time kept
changed definition, process running                                  stopped and started again: a new pid
disabled -> enabled                                                  started
not running, not selected                                            stays defined and disabled
a service no longer declared, so absent from config.json              stopped and removed from the instance
```

### Startup wait

```text
# product:process-compose-launch, product:truthful-service-readiness; reference: lifecycle_service.py:258-278
awaited  := the selected services that declare [service.health]; none -> Ok at once
deadline := now + budget (provider-contract.md, Invocation: --timeout, 120.0 s unless given)
every 500 ms:
    list; a failed or malformed list counts as no process seen
    an awaited process with status Completed, Error, or Skipped
        -> PcFailure::FailedBeforeReady naming each such service, sorted; checked before readiness
    every awaited process has is_ready "Ready" -> Ok
    deadline passed -> PcFailure::NotReady naming the budget, each waiting service sorted, <state>/logs, and
                       daemon.log
an unprobed selected service is not awaited: its readiness is the common wait's
(decision:running-environments/service-orchestration/readiness-enforcement)
```

```mermaid
sequenceDiagram
    participant D as dispatch
    participant P as process-compose provider
    participant S as process-compose CLI
    participant M as daemon
    D->>P: up(alpha/api, env, budget)
    P->>P: root, load, select {api, db}, lock, inspect = Absent
    P->>P: render(enabled {}) -> config.json
    P->>S: up -D -t=false -U -u sock -f config.json -L daemon.log
    S->>M: start detached, all processes disabled
    P->>S: process list (every 100 ms, up to 15 s)
    P->>P: /proc scan -> state.json {sid, socket}
    P->>S: project update (enabled {db})
    P->>S: project update (enabled {db, api})
    loop every 500 ms until ready, failed, or budget
        P->>S: process list -o json
    end
    P-->>D: Ok, or ProviderFailure exit 1
```

### Down

```text
# product:process-compose-recovery; reference: lifecycle_service.py:114-142
down(call, target, env):
 1  scope, socket := socket_path(scope); rooted := the scope root is a directory
 2  not rooted and no socket file -> one warning: the scope has no running instance; Ok
 3  rooted -> take the lock; otherwise Unlocked actions
 4  state := state.json (instances.md, Daemon identity)
 5  no socket file and no state -> one warning: no running instance; Ok
 6  a socket file exists and the presence check fails (process-compose is not on PATH):
      state present, alive(state.sid) false -> Session reaping(state.sid); remove the socket file and state.json; Ok
                                               (Linux only, as Recover)
      not Linux                             -> PcFailure::RecoveryUnsupported, as Recover
      state present, alive(state.sid) true  -> PcFailure::BinaryMissing { left: (scope, socket) }: the daemon, sid
                                               named, is left running and nothing is signalled
      no state                              -> PcFailure::BinaryMissing { left: (scope, socket) }: whatever answers
                                               on the socket is left running; the socket file is kept
    registered deviation, decision:running-environments/provider-process-compose/reference-corrections
    (product:process-compose-recovery): the reference's list call fails first
    with the operating system's message, so a dead daemon is not cleaned up without the supervisor and nothing names
    what was left running (lifecycle_service.py:126, cli_process_compose_client.py:87-91)
    otherwise inspect(scope, socket, sup):
      Absent or Stale -> Recover; Ok
      Malformed       -> PcFailure::Malformed
 7  presence check
 8  whole scope (Target.service absent or "*"):
      down; a failure -> PcFailure::Call, state kept
      state present and alive(state.sid) false -> Session reaping(state.sid)
      remove the socket file; remove state.json; Ok
    otherwise:
      load(call.files, root, call.diagnostics); Err -> PcFailure::Declarations
      resolved := Selection; none -> PcFailure::NoMatch
      names := the resolved names the Live instance lists, in list order; none -> PcFailure::NoLiveMatch
      stop each, in order; the first failure ends the action, later names not stopped
a whole-scope down reads no declaration, so a declaration file that no longer loads still lets an instance be stopped
```

A partial stop leaves the daemon and every other process running. When the stopped processes were the last running ones
the supervisor ends its daemon itself ("Project completed", process-compose 1.122.0) and removes its socket; the next
action then finds Absent, and a later down with state.json recovers through step 6.

### Restart

```text
# product:process-compose-recovery, product:service-control-outcomes; reference: cli.py:131-144,
# lifecycle_service.py:144-158
restart(call, patterns):
 1  each pattern parsed: bare -> <scope>/*; "<scope>/" -> <scope>/*
    a scope segment empty or holding *, ?, or [ -> PcFailure::ScopeNotConcrete; checked for every pattern before
    any call, so nothing is restarted (product:process-compose-feature-limits: a scope wildcard is refused before
    mutation)
 2  presence check
 3  load(call.files, root, call.diagnostics); Err -> PcFailure::Declarations
 4  for every scope, resolved := the scope's declared names any of its globs matches (Selection); a scope with none
    -> PcFailure::RestartNoMatch, before any lock is taken or restart call made
    registered deviation, decision:running-environments/provider-process-compose/reference-corrections
    (product:precise-service-selection): the reference resolves scope by
    scope, so `restart beta/api alpha/nosuch` restarts beta/api before it fails (cli.py:140-143)
 5  scopes in first-seen order, each with its service globs in given order; per scope:
      rooted := the scope root is a directory; not rooted and no socket file -> PcFailure::NothingToRestart
      rooted -> take the lock; otherwise Unlocked actions
      inspect(scope, socket, sup): not Live -> PcFailure::NothingToRestart (Malformed -> PcFailure::Malformed)
      names := step 4's resolved names the Live instance lists, in list order; none -> PcFailure::RestartNoMatch
      restart each, in order
    the first failure ends the action; later scopes are not restarted
restart re-renders nothing: a changed declaration needs up. Each restarted process runs its launch line again and so
resolves fresh scope values (supervisor-config.md, Launch line); restart claims no readiness
```

### Recover

```text
# product:process-compose-recovery, engineering:process-compose-instance-authority
# decision:running-environments/provider-process-compose/recovery-platforms
# reference: lifecycle_service.py:280-292
recover(scope, socket):
  not Linux, and the instance is Stale
                   -> PcFailure::RecoveryUnsupported naming the scope and the socket, with guidance: stop the daemon's
                      processes by hand, remove the socket file, then run `winter service down <scope>` again; the
                      socket file is kept and nothing is signalled
                      registered deviation under the decision: the reference removed the socket after a scan of an
                      absent /proc found nothing to reap
  state present (Linux only: state.json is written nowhere else, instances.md, Daemon identity):
    alive(state.sid) -> PcFailure::AliveNotAnswering naming the sid and the socket; nothing removed or signalled
    otherwise        -> Session reaping(state.sid); a count > 0 -> one warning naming it
  remove the socket file; remove state.json
missing, unreadable, or unparsable state authorizes no signal: only the socket file and state.json are removed
```

### Session reaping

```text
# reference: modules/instance/internal/proc_session_reaper.py:45-60
members(sid)  every pid of host.pids() whose stat session == sid and alive(pid)
reap(sid)     m := members(sid); signal(Term) each
              poll every 100 ms while members(sid) is not empty, up to 3 s
              signal(Kill) each of members(sid) still left
              NoSuchProcess and NotPermitted are ignored; returns |m|
called only for a sid that state.json recorded and whose leader alive() reads as gone, so a dead daemon's
orphans are ended and no other session is swept
```

### Unlocked actions

```text
# product:process-compose-recovery; decision:running-environments/provider-process-compose/recovery-platforms
# reference: lifecycle_service.py:160-163
down or restart of a scope whose root is not a directory but whose socket file exists (only the fallback socket,
instances.md, Socket layout, outlives its root):
    the lock is not taken, since it lives under the root and the root is never recreated
    one warning names the scope and says the action runs without the scope lock, so a concurrent action on it is
    not excluded
    registered deviation, decision:running-environments/provider-process-compose/reference-corrections
    (product:process-compose-recovery): the reference acts unlocked without a warning (lifecycle_service.py:160-163)
    state.json, under the missing root, reads as no state, so Recover signals nothing
a primary socket under a removed root is gone with it: the scope reads as having no instance, and a daemon still
running there is not found
```

### Destroy integration

```text
# product:process-compose-instances; reference: hooks/destroy-worktree.sh
ws destroy stops an env's services through `service down <env>`'s dispatch (destroy.md, Service stop), which calls
this provider's down with Target <env>: whole-scope Down above, before any worktree is removed
covered by Down   the daemon and its processes stopped; a dead daemon's socket and state cleared and its orphans
                  reaped (Recover); a missing root a warning and Ok
not reproduced    the hook script and its python3 call; its `|| true` holds through destroy.md, Service stop: a
                  failed down is a warning naming this provider, and teardown goes on
after Ok          the supervisor's `down` returned 0; the socket file and state.json are gone
state             env_state below; destroy.md, Service stop, removes it once every down call for the env returned Ok
```

```rust
// crates/core/src/services/process_compose.rs — ServiceProvider::env_state (provider-contract.md, Domain)
// Pure. Never the <runtime>/winter-pc-<uid>/ fallback socket directory, which is shared by every scope of the user.
fn env_state(&self, root: &Path, env: &str) -> Vec<PathBuf> {
    vec![root.join(env).join(".winter/process-compose")]
}
```

destroy.md is
[../../../parallel-workspaces/environment-lifecycle/spec/destroy.md](../../../../delivered/parallel-workspaces/environment-lifecycle/spec/destroy.md).
