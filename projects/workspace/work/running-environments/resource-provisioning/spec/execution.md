# Provision execution

How a built [plan](./plan.md) runs: phases in order, the scope environments, the handler, stage, and phase outcomes,
what goes on after a failure, and interrupts. One handler's processes are the Launch of
[provision-declarations.md](./provision-declarations.md); the required-services check is
[service-check.md](./service-check.md); every outcome named here is an event of [events.md](./events.md). Reference
locations are paths under `tools/winter-cli/src/winter_cli/` of the `winter-workspace` repository at `b57b020`.

## Domain

```rust
// crates/core/src/provision/execute.rs
// engineering:provision-failure-boundaries, engineering:provision-effect-ownership
pub fn run(ports: &Ports<'_>, env: &ProcessEnv, diagnostics: &mut Diagnostics<'_>, workspace: &Workspace,
    registry: &BTreeMap<String, i64>, plan: &Plan, dispatch: &DispatchPorts<'_>, scopes: &mut Scopes,
    sink: &mut ProvisionSink<'_>) -> Executed;
// dispatch: the invocation's DispatchPorts (provider-contract.md, Dispatch and Provider set), built once by the entry
// that calls run, provision::run (commands.md) or env_destroy::run (destroy.md), from its ports, host, interrupts, and
// env (its command file passes host and interrupts as cx.host and cx.interrupts), its loaded Workspace, and the list
// one services::builtin() call answered; its workspace, snapshot, files, programs, and interrupts are the
// run's workspace, env, ports.files, ports.programs, and the invocation's Interrupts. run reads the Interrupts from it
// and hands it to service-check.md's check; it calls no provider itself
pub enum Executed {
    Completed(Vec<PhaseOutcome>),    // every phase of the plan, in order, each with its closing event written
    Interrupted(Vec<PhaseOutcome>),  // the same, after an interrupt (Interrupts, below)
    Stopped(Termination),            // the sink could not write; no further event
}

// The scope environments of one invocation: compute(Launch) of consumers.md at most once per scope, kept for every
// later handler of the scope
// It is built with the invocation's registry (commands.md, Running, step 2). launch takes compute's own inputs
// (consumers.md, Domain), so running handlers needs no DispatchPorts. It implements provider-contract.md's ScopeEnvs:
// get with Consumer::Launch answers the entry launch keeps, computing it on the first call for the scope from the
// inputs DispatchPorts gives compute (provider-contract.md, Dispatch), so service-check.md's dispatch_with and the
// handlers read one entry, whichever asks first; get with Consumer::Observe computes compute(Observe) on its first call
// for the scope, runs no lookup (consumers.md), and keeps that result apart from the Launch entry, as ScopeEnvs requires
// of every implementation; no caller reaches it, since dispatch_with is called with Verb::Up alone (service-check.md)
pub struct Scopes { /* registry; (scope name, consumer) -> Result<Computed, EnvError> */ }
impl Scopes {
    pub fn new(registry: BTreeMap<String, i64>) -> Self;
    pub fn launch(&mut self, ports: &Ports<'_>, interrupts: &Interrupts, workspace: &Workspace,
        diagnostics: &mut Diagnostics<'_>, scope: &str) -> &Result<Computed, EnvError>;   // computes on first call only
}
impl ScopeEnvs for Scopes { /* get(.., Launch) is launch */ }

pub enum Status { Ok, Aborted, Error }                       // "ok" | "aborted" | "error", the reference's values
pub struct PhaseOutcome {
    pub scope: PhaseScope,
    pub status: Status,
    pub aborted_at: Option<Stage>,                           // Some exactly when status is Aborted
    pub stop: Option<Stop>,                                  // why the phase ended before its plan did
    pub not_attempted: Vec<StepRef>,                         // acting steps that never started a command
}
pub struct StepRef { pub stage: Stage, pub label: String, pub name: Option<String> }
pub enum Stop {
    Precondition(Precondition),
    Interrupted,
    NotAttempted(NotAttempted),
}
pub enum Precondition {
    EnvMissing { env: String, path: PathBuf },               // <root>/<env> is not a directory
    ProjectWorktreeMissing { label: String, name: Option<String>, project: String, path: PathBuf },
    Scope { scope: String, error: Box<EnvError> },           // compute(Launch) failed, Interrupted excepted
}
pub enum NotAttempted {
    WorkspacePhase,                                          // the Workspace phase did not end Ok
    EarlierPrecondition { scope: String },                   // an earlier phase stopped on a precondition
    Interrupted,
}

pub struct HandlerOutcome {                                  // one per leg run, as the reference reports one per leg
    pub stage: Stage, pub scope: HandlerScope, pub label: String, pub name: Option<String>,
    pub action: Action,                                      // the leg
    pub service_check: Option<String>,                       // service-check.md, Summary
    pub runs: Vec<CwdRun>,                                   // one per working directory that ran, in order
    pub error: Option<String>,                               // a command that could not start
}
pub struct CwdRun { pub cwd: PathBuf, pub exit: i32 }        // negative: ended by that signal
impl HandlerOutcome { pub fn ok(&self) -> bool; }            // no error, and every run exited 0
```

## Flows

### Phases

```text
# reference: modules/provision/handler.py:81-96, provision_service.py:255-324
execute::run(plan)
  for each phase, in order:
    a phase not to be attempted (Failure boundaries) -> Started, Finished { status Error, stop NotAttempted }; next
    Started
    Env phase   <root>/<env> not a directory, gone since commands.md, Running, step 4 -> Precondition EnvMissing,
                before any stage; this precondition holds back no later phase
    per stage of the phase:
      SubtargetStarted
      no step   -> NoHandlers; next stage
      check     `required` empty (always so under Off) -> no check and no ServiceCheck
                Run    -> service-check.md, then ServiceCheck with its outcome; a failed check fails the stage
                          before any of its handlers runs, except CheckFailure::Scope of the phase's own scope,
                          which is Precondition Scope, as scopes.launch's Err below
                Bypass -> ServiceCheck with no outcome: the bypass, Summary "skipped"
      per step, in order:
        notice  -> HandlerWarn
        per leg, in order:
          scope     scopes.launch(<the phase's scope>); Err -> Precondition Scope (provision-declarations.md, identity)
          project   `project` set and <root>/<env>/<project> not a directory
                    -> clean: ExecutionError, HandlerResult with that error, the handler fails
                       apply, destroy, reset: Precondition ProjectWorktreeMissing
          cwds      as provision-declarations.md, Launch; per cwd, in order:
                    ExecutionStarted; per command, in order, ExecutionOutputLine per line; ExecutionCompleted with
                    the cwd's exit; a non-zero exit ends that cwd's commands, and the next cwd still runs
                    a command that cannot start -> ExecutionError; the leg's later cwds are not attempted
          HandlerResult, then the failure boundary of the action when the leg failed
          a failed leg of a reset's [destroy, apply] ends the handler: apply is not run
    Finished { status, aborted_at, stop, not_attempted }
```

### Failure boundaries

```text
# product:preparation-partial-results, engineering:provision-failure-boundaries
# reference: modules/provision/provision_service.py:267-324,569-856, execution_service.py:142-239
a handler fails       when one of its legs is not ok
a stage fails         when its check failed or one of its handlers failed

                      apply                        destroy, reset               clean
handler fails         the phase stops: no later    the phase stops: no later    the stage's later handlers and the
                      handler or stage runs        handler or stage runs        later stages still run
check fails           as a handler failure, before the stage's first handler (service-precondition-policy)
phase status          follows the action of the leg that failed, not the run's: a failed apply leg, a reset's
                      [destroy, apply] or ResetDegraded apply included, gives Aborted with aborted_at the stage; a
                      failed destroy or reset leg gives Error; under clean, Error once any stage failed, at the end
                      (provision_service.py:783-810,843-856); a failed check under apply gives Aborted, else Error
precondition          the phase stops: Error, stop Precondition; every later phase is NotAttempted
                      EarlierPrecondition, except after EnvMissing, where the next phase still runs
                      (decision:running-environments/resource-provisioning/missing-environment-outcome);
                      ProjectWorktreeMissing under clean is a handler failure instead

after a phase         Workspace phase not Ok  -> every Env phase is NotAttempted WorkspacePhase
                      Env phase not Ok, by a handler or check failure -> the next phase still runs
                      Env phase stopped by a precondition other than EnvMissing -> later phases NotAttempted
                      EarlierPrecondition

registered deviation, decision:running-environments/resource-provisioning/shared-cleanup-policy: a failed Workspace
phase holds back every environment, since its handlers run once for all; the reference reran them for each one
registered deviation, decision:running-environments/resource-provisioning/service-precondition-policy: a failed check
fails its stage; the reference raised, ending the invocation after earlier environments ran
(provision_service.py:294-300)
registered deviation, decision:running-environments/resource-provisioning/partial-run-reporting: a phase not attempted
is reported, with its cause, by its own Started and Finished, and Finished lists the acting steps that never started;
the reference writes nothing for an environment after the one that raised (handler.py:82-92) and names only the aborted
stage
nothing is rolled back: a handler's effects before its failure stay, and a reset's destroy leg is not undone
```

### Missing environments

```text
# decision:running-environments/resource-provisioning/missing-environment-outcome, product:preparation-partial-results
after the last phase, or after the run stopped on an interrupt, each Env phase of Plan.missing (commands.md,
Running, step 4), in order:
    Started { scope: <env>, stages: Plan.stages, action, envs: [<env>] }
    Finished { status Error, aborted_at null, stop Precondition EnvMissing,
               not_attempted: that Env phase's acting legs }
the run's exit is then 1 (commands.md, Running, step 9), whatever the other phases ended
preview writes the same pair, at the same point (preview.md)
a sink that stopped writes none of them
```

### Scope environments

```text
# decision:running-environments/resource-provisioning/handler-environment
# consumers.md = ../../../../delivered/running-environments/scope-environment/spec/consumers.md
consumer      Launch: lookups run (consumers.md, Failure by consumer, When lookups run)
when          scopes.launch(scope) before the first command of the scope's first acting leg; never for a phase or
              stage with no acting step, so a run with no handler runs no lookup
once          per scope per invocation: the Workspace phase's "workspace", and each env, for every handler of that
              scope and for the services service-check.md starts for it, through dispatch_with (provider-contract.md,
              Dispatch); an Observe computation of the check's status calls runs no lookup (consumers.md)
```

### Interrupts

```text
# registered deviation, decision:running-environments/resource-provisioning/interrupt-closing-outcome: the reference
# ends at once with the aborted notice and writes no closing event (cli.py:434-436)
defer         provision and clean defer the interrupt (Interrupts::defer, runtime.md) from the first phase until the
              last closing event is written, then release; preview does not defer
              # runtime.md = ../../../../delivered/parallel-workspaces/component-runtime/spec/runtime.md
the command   runs in the binary's process group (provision-declarations.md, Launch), so a terminal's SIGINT reaches it
              itself; the binary sends it nothing and waits for it to end, as service up's dispatch lets the running
              action return (provider-contract.md, Fan-out)
then          pending() is read after each command, lookup, and service-check call returns; once true: no later
              command, working directory, leg, handler, stage, or phase starts
              HandlerResult for the running handler, with the runs it made
              Finished { status Aborted at the running stage under apply, else Error; stop Interrupted }
              each later phase: Started, Finished { status Error, stop NotAttempted Interrupted }
              Executed::Interrupted; the command file ends as Termination::Aborted { interrupted: true }, exit 1, as the
              reference's interrupt does
SIGTERM, SIGHUP, SIGQUIT   the default disposition, as runtime.md gives; no closing event
```

### Stdout that cannot be written

```text
a sink Err   the running command is waited for and its output dropped; nothing later starts; no further event;
             Executed::Stopped with the sink's Termination (results-and-exit-codes.md, A stdout that cannot be written)
```

provider-contract.md is
[../../service-orchestration/spec/provider-contract.md](../../service-orchestration/spec/provider-contract.md),
results-and-exit-codes.md
[../../../../delivered/parallel-workspaces/component-runtime/spec/results-and-exit-codes.md](../../../../delivered/parallel-workspaces/component-runtime/spec/results-and-exit-codes.md).
