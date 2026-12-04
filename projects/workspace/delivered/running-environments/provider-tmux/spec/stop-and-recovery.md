# Stop and recovery

The tmux provider's `down` and `restart`, the bounded termination of a pane's descendants, the destroy integration, and
what Winter does and advises when ownership, declarations, or the platform get in the way. Sessions, `Ownership`, target
resolution, and Launch preflight are [sessions-and-launch.md](./sessions-and-launch.md). Reference locations are paths
under `src/` of the `winter-service-tmux` repository at `30b8ce1`; `hooks/` and `workflow/` paths are from its root.
Message wording is the binary's own (`decision:functional-parity`). Every failure is a `ProviderFailure` with exit `1`;
`down` and `restart` do not defer interrupts
([runtime.md](../../../../delivered/parallel-workspaces/component-runtime/spec/runtime.md), Interrupts and signals), so
SIGINT ends the invocation where it lands.

## Domain

```rust
// crates/core/src/services/tmux/processes.rs — engineering:tmux-process-ownership
// The process walk the reference does with pgrep and ps, run through call.programs; a unit test substitutes a
// table of its own. Signals and sleeps are call.host's (provider-contract.md, Domain, ProviderHost): Signal and
// SignalError are the contract's.
pub(crate) trait ProcessTable {
    fn children(&self, pid: u32) -> Result<Vec<u32>, ProcessError>;     // pgrep -P <pid>
    fn elapsed(&self, pid: u32) -> Result<Option<u64>, ProcessError>;   // ps -o etimes= -p <pid>
}
pub(crate) enum ProcessError {
    Missing { program: &'static str },                                  // "pgrep" or "ps" not on B's PATH
    Failed { program: &'static str, exit: Exit, stderr: String },       // pgrep exit >= 2; ps rejecting its options
}

pub(crate) struct Terminated {                                         // every walked descendant was signalled
    pub unsent: Vec<(u32, Signal, SignalError)>, // a signal that failed for a reason other than NoSuchProcess
}
pub(crate) enum TerminationFailure {
    Inspection(ProcessError),                    // the table could not be read: nothing is known to be stopped
    Unsupported(&'static str),                   // host.os(), when it is not Linux; nothing was signalled
}
// Ends every descendant of each root; never signals a root (a pane shell).
pub(crate) fn terminate(table: &dyn ProcessTable, host: &dyn ProviderHost, roots: &[u32])
    -> Result<Terminated, TerminationFailure>;
```

## Interfaces

### Process table

```text
# engineering:tmux-process-ownership; reference: service_orchestrator/modules/orchestrate/internal/pgrep_process_reaper.py
children      pgrep -P <pid>: exit 0 -> the decimal pids of stdout, one per line; exit 1 -> none
              exit >= 2 -> ProcessError::Failed
              registered deviation, decision:running-environments/provider-tmux/recovery-identity:
              the reference read any exit's empty stdout as no children (pgrep_process_reaper.py:66-78)
descendants   children walked depth first, each child's descendants before the child; the root excluded
has a child   children(pid) non-empty (sessions-and-launch.md, Up; observation-and-logs.md, Status)
elapsed       ps -o etimes= -p <pid>: stdout trimmed, a decimal -> Some(seconds); empty or not decimal -> None
              (the process is gone); ps exiting non-zero with stderr, as a ps without the etimes keyword does ->
              ProcessError::Failed, which an uptime probe reads as unhealthy and doctor reports
              (diagnostics.md, process inspection)
              registered deviation, decision:running-environments/provider-tmux/recovery-identity:
              the reference read a failing ps as None (pgrep_process_reaper.py:142-164)
programs      pgrep and ps are looked up on B's PATH, stdin null, output captured; absent -> Missing
signals       call.host.signal(pid, Term | Kill); a pid is only ever one walked from a pane of an Owned session
platform      Linux only: call.host.os() == "linux" (provider-contract.md, Domain, ProviderHost), so a test sets
              another system on its in-memory host; procps-ng pgrep and ps
              any other system -> terminate signals nothing and answers TerminationFailure::Unsupported; status
              and uptime probes still read the table, their failures reported, never read as an absent process
              registered deviation, decision:running-environments/provider-tmux/recovery-identity: the reference reaped on every system
```

### Termination

```text
# product:tmux-owned-recovery, engineering:tmux-process-ownership
# reference: service_orchestrator/modules/orchestrate/internal/pgrep_process_reaper.py:80-123
terminate(roots)
 0  platform not Linux -> TerminationFailure::Unsupported(<os>); no step below runs, nothing is signalled
 1  first   descendants of each root, roots in order
 2  TERM    host.signal(pid, Signal::Term) for each pid of first; NoSuchProcess ignored; NotPermitted or Other
            kept in unsent
 3  wait    host.sleep(1 s)
 4  second  descendants of each root again, so a child forked during the wait is reached
 5  KILL    host.signal(pid, Signal::Kill) for each pid of second; NoSuchProcess ignored; others kept in unsent
 6  result  Terminated { unsent }; nothing checks for survivors after the kill
    a ProcessError at any step stops the walk -> TerminationFailure::Inspection
the caller writes one warning on stderr per unsent entry, naming the pid, the signal, and the error; an unsent signal
never fails the action that called terminate
a descendant that left the pane's tree before step 1 (a daemon re-parented to init) is not reached: the bound is the
owned pane's tree, never a name, an environment suffix, or a process group
```

## Flows

### Down

```text
# product:tmux-owned-recovery, product:service-control-outcomes
# reference: service_orchestrator/modules/orchestrate/orchestrator_service.py:752-797, dispatch_service.py:214-236
down(target, env)               env is the Observe computation; down reads none of its values
 1  load; session name; Target resolution -> Whole, or Services
 2  sessions -> Ownership of the name
      Absent     -> one notice "no running session <name>"; Ok
      Foreign    -> one warning naming the session and its owner: nothing of this workspace runs under it; Ok;
                    nothing is signalled or killed
      Unmarked   -> failure naming the session: ownership unproven, nothing was stopped; options as Recovery
      Owned      -> 3
 3  panes
      Services   each selected service in declaration order whose pane is present: terminate([its pane pid]);
                 a missing pane is skipped; the session and every unselected pane are left running
                 one notice "stopped <names, sorted> in <name>; session still running"
      Whole      terminate(every pane pid), then kill the session
                 one notice "stopped services of <scope> (session <name>)"
 4  each unsent signal of a Terminated -> one warning, as Termination gives; the notice of step 3 is still written
    any TerminationFailure -> failure naming each service or the scope and the failure; under Inspection, for Whole,
    the session is still killed first, so tmux's SIGHUP reaches the pane shells; under Unsupported the session is
    left as it is and the failure names the operating system and how to stop the panes' processes by hand
    (decision:running-environments/provider-tmux/recovery-identity)
    a failed kill -> failure naming the session
    tmux or pgrep missing -> failure: nothing is reported stopped that was not checked
```

Registered deviation, `decision:running-environments/provider-tmux/recovery-identity`: the reference stops and kills any
session of the name, another workspace's included, and treats an unmarked one as its own.

### Restart

```text
# product:tmux-owned-recovery, product:tmux-launch-behavior, product:service-control-outcomes
# reference: service_orchestrator/cli.py:158-196, dispatch_service.py:377-460, orchestrator_service.py:1072-1134
restart(patterns)           no scope values arrive (provider-contract.md, Restart routing)
 1  load; Target resolution for restart and logs (sessions-and-launch.md); any pattern selecting nothing -> failure;
    nothing restarted
 2  preflight, every selected scope, workspace first, before any signal:
      the session Owned, else failure for that scope: Absent "no running session <name>", Foreign, or Unmarked
      Launch preflight for the selected services, S from the scope source with --resolve when a selected service
      has a non-empty [env]; the same lines up builds, the capture writer included (decision:running-environments/provider-tmux/log-mode-support)
      panes: each selected service's pane present, else failure naming `<w>.<p>`, the service, and the session
    any scope failing -> one failure naming each failing scope; nothing is terminated or sent
 3  per scope, per selected service in selection order:
      terminate([its pane pid])
        TerminationFailure -> recorded; this service's line is not sent
        Terminated         -> one warning per unsent signal, as Termination gives; send its line; one notice
                              "restarted <name> in <name>:<w>.<p>"
 4  anything recorded -> failure naming each service and its TerminationFailure; the others stay restarted
    else Ok
restart runs no dependency wait, no startup retry, and no hook; the pane's own `winter env <scope> --resolve` gives the
relaunched command fresh scope values (decision:running-environments/scope-environment/lookup-execution-policy)
```

### Destroy integration

```text
# product:running-environments/resource-provisioning/destroy-stops-services; destroy.md, Service stop
ws destroy <env>   its Service stop step is `service down <env>`'s dispatch, so this provider's part is down with
                   Target { scope: <env>, service: None }: Whole, as above; the workspace session is never selected
                   Absent -> Ok; Owned -> stopped and killed; Unmarked, a TerminationFailure, an unreadable
                   declaration file, or tmux missing -> a failed call, which destroy reports as a warning naming
                   this provider while teardown goes on, with or without `--strict`; this provider's env_state is
                   then kept
replaced           the reference's on_env_destroy hook (hooks/destroy-worktree.sh) and its `down --tmux-only` path,
                   whose env-suffix match killed every session ending "-<env>" when declarations were unreadable
                   (service_orchestrator/env_cli.py:156-190): no suffix ever authorizes a stop (product:tmux-owned-recovery)
```

```rust
// destroy.md, Service stop, state: removed once down for the env returned Ok; pure, the path need not exist.
// The Capture writer's and Retention's directory; the workspace scope's <root>/.winter/logs is never returned.
fn env_state(&self, root: &Path, env: &str) -> Vec<PathBuf> { vec![root.join(env).join(".winter").join("logs")] }
```

destroy.md is
[../../../parallel-workspaces/environment-lifecycle/spec/destroy.md](../../../../delivered/parallel-workspaces/environment-lifecycle/spec/destroy.md).

### Recovery

What each failure mode does and the guidance its message carries. Every guidance names a command the person runs; Winter
runs none of them for them. Doctor's checks are [diagnostics.md](./diagnostics.md).

| Situation                                       | Winter                                                                            | Guidance in the message                                                                                     |
| ----------------------------------------------- | --------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| Declaration file unreadable or faulty           | every action fails before any tmux call; nothing is signalled                     | fix the named key; `tmux -L winter list-sessions -F '#{session_name} #{@winter-workspace}'` shows what runs |
| Session of the name, unmarked                   | `up`, `down`, `restart` refuse; status `unknown`                                  | confirm it is this workspace's, then `tmux -L winter kill-session -t '=<name>:'` and `up`                   |
| Session of the name, another workspace's        | `up` and `restart` refuse; `down` changes nothing; status `stopped`               | set another `service_prefix` (or `session_prefix`) for one of the workspaces                                |
| Prefix changed while sessions ran               | the old-named sessions are not this name, so nothing touches them                 | doctor lists them; `tmux -L winter kill-session -t '=<old name>:'` after confirming                         |
| Layout interrupted (hook failed, panes missing) | `up` reports failure, or "already running" naming missing panes; status warns     | `winter service down <scope>` then `winter service up <scope>`                                              |
| Server started dirty, or by hand                | doctor warns; Winter never restarts the server                                    | stop every scope using it, confirm `tmux -L winter ls` is empty, then `up`                                  |
| Sessions on the default server                  | not reached by any action                                                         | `tmux -L default kill-session -t '=<name>:'`, then `up`                                                     |
| Not Linux                                       | `down`, `restart`, and startup retries signal nothing and fail; the session stays | stop the panes' processes by hand, then `tmux -L winter kill-session -t '=<name>:'`                         |
| pgrep or ps missing, or rejecting the options   | `down` and `restart` fail; uptime probes unhealthy; doctor fails the check        | install the procps tools, or stop the panes' processes by hand                                              |
