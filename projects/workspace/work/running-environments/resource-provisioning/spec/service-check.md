# Required services

The check a stage runs before its handlers when they declare `required_services`: which services count as satisfied,
which are started and how, the wait, the failures, and what the result says. The rule is
`decision:running-environments/resource-provisioning/service-precondition-policy`. Every provider call goes through the
dispatch of [provider-contract.md](../../service-orchestration/spec/provider-contract.md): Activation, Ownership,
Fan-out, and Readiness. Tokens are validated when the plan is built ([plan.md](./plan.md), Required services); the stage
boundary a failed check takes is [execution.md](./execution.md), Failure boundaries. Reference locations are paths under
`tools/winter-cli/src/winter_cli/` of the `winter-workspace` repository at `b57b020`.

## Domain

```rust
// crates/core/src/provision/services.rs — engineering:provision-service-seam, product:required-service-preconditions
// Called only from execute::run, only for a stage whose `required` is not empty, only under CheckMode::Run;
// stage execution itself starts no service, and a dependency stage never has a required service
// (provision-declarations.md, Provision entry)
pub fn check(ports: &Ports<'_>, env: &ProcessEnv, diagnostics: &mut Diagnostics<'_>, workspace: &Workspace,
    registry: &BTreeMap<String, i64>, required: &[ServiceToken], scopes: &mut Scopes) -> CheckOutcome;
    // scopes: the run's (execution.md), handed to dispatch_with

pub struct CheckOutcome {
    pub satisfied: Vec<ServiceToken>,          // running before the check, then ready
    pub started: Vec<Started>,                 // started by the check, in start order
    pub failure: Option<CheckFailure>,         // None: the check passed
}
pub struct Started { pub token: ServiceToken, pub provider: Backend }   // an Ok cell call of the `up` dispatch
pub enum CheckFailure {
    NoProvider,                                                   // no active provider (Activation)
    Dispatch(DispatchError),                                      // RemovedLayout or Collision; no provider was called
    Unknown { tokens: Vec<ServiceToken> },                        // no active provider declares them
    Scope { scope: String, error: Box<EnvError> },                // a cell's CellResult::Scope
    Start { provider: Backend, target: String, exit: u8, message: String, not_made: Vec<(Backend, String)> },
    NotReady { timeout: Duration, unhealthy: Vec<ServiceToken>, not_running: Vec<ServiceToken>,
               absent: Vec<ServiceToken>, failed_status: Vec<Backend> },
    Interrupted,
}
```

## Flows

### Check

```text
# decision:running-environments/resource-provisioning/service-precondition-policy
# reference: modules/provision/service_check_service.py:48-120
1. providers   the active providers (provider-contract.md, Activation); none -> NoProvider
2. catalog     every active provider's `declared`, read once per check, as Ownership reads it; a token is declared
               when a provider declares <service> with the token's kind: a Workspace service for workspace/<service>,
               an Env service for <env>/<service>; this holds with one active provider too
               a provider whose `declared` fails -> Ownership's warning; it declares nothing for this check
               any token no provider declares -> Unknown, naming each; nothing is started
               # catalog membership only, never taken as evidence that a service runs
               registered deviation, decision:running-environments/resource-provisioning/required-service-validation:
               the reference reads no catalog, counts such a token as down, and starts its whole owning scope
               (service_check_service.py:99-119)
3. observe     collect_status(ports, diagnostics, tokens) (provider-contract.md, Status and readiness); a token is
               running when Ran's document lists <scope>/<service> with state running
               a Failed or Scope status cell: the tokens of its cell are not running
               NoProvider -> NoProvider; Err(e) -> Dispatch(e); interrupted -> Interrupted
4. start       dispatch_with(ports, diagnostics, Verb::Up { budget: 120.0 s }, patterns, scopes) (provider-contract.md,
               Dispatch), with the run's Scopes, so each scope's compute(Launch) is the one its handlers get:
               once per scope per invocation (decision:running-environments/resource-provisioning/handler-environment);
               patterns the tokens not running, each one <scope>/<service>, in token order: one call per filter, so
               only the named services start, never the rest of their scope, and no Implicit workspace start precedes
               it; every token running at 3 -> no dispatch
               Err(e)                   -> Dispatch(e)
               NoProvider               -> NoProvider
               NoCell                   -> Unknown, naming every token to start
               Ran, a Failed cell       -> Start with its provider, target, code, and message, and every NotMade
                                           cell; the Ok cells before it are `started`
               Ran, a Scope cell        -> Scope with the EnvError Scopes holds; execute::run maps a Scope of the
                                           phase's own scope to Precondition::Scope, the boundary that scope's
                                           first handler would meet without a check (execution.md, Failure
                                           boundaries); a Scope of another scope, workspace in an Env phase, is a
                                           failed check
               Ran, interrupted         -> Interrupted
               Ran, every cell Ok       -> each token started
               the check writes the failure as its ServiceCheck event (events.md); dispatch itself writes only
               Ownership's and compute(Observe)'s warnings
5. wait        await_ready(ports, diagnostics, tokens, ReadyRule::RunningAndHealth, 120.0 s) (provider-contract.md,
               Status and readiness), every required token, those already running included; 120.0 s is service up
               --wait's default
               the rule adds state running to Readiness's, so a service with no probe (health unknown) passes once
               it runs, as the decision says, and a listed stopped or unknown-state service holds the wait; the
               reference also required running (service_check_service.py:146-174)
               Ready -> the check passes; TimedOut -> NotReady with its lists; Interrupted -> Interrupted;
               NoProvider -> NoProvider; Err(e) -> Dispatch(e)
6. outcome     satisfied: running at 3; started: started at 4; on failure both lists still hold what happened
               every service started stays running, whatever the outcome: the check stops nothing, and records nothing
interrupt      pending() after a dispatch call or a poll -> Interrupted; no later call or poll
               (execution.md, Interrupts); the invocation then ends Termination::Aborted { interrupted: true }, exit 1,
               the row of results-and-exit-codes.md, Interrupts and prompts, for an interrupt outside the service
               paths: this poll is provisioning's, not `service up --wait`'s, whose interrupt is exit 130

registered deviation, service-precondition-policy: the reference counts a service as satisfied when its state is
running, whatever its health; starts the whole owning scope with `up <scope>`, so every service of the env or the
workspace started; and polls nothing after the start (service_check_service.py:99-120, 146-190)
registered deviation, service-precondition-policy: a failed check fails its stage (execution.md); the reference raised
a command error that ended the invocation, NoProvider included (service_check_service.py:89-97,110-115)
```

results-and-exit-codes.md is
[../../../../delivered/parallel-workspaces/component-runtime/spec/results-and-exit-codes.md](../../../../delivered/parallel-workspaces/component-runtime/spec/results-and-exit-codes.md).

### Summary

The `service_check` value of each `handler_result` of the stage (events.md):

| Stage                        | Value                                             | Reference                          |
| ---------------------------- | ------------------------------------------------- | ---------------------------------- |
| `required` empty             | `null`                                            | `service_check_service.py:72-74`   |
| `--no-service-check`, Bypass | `"skipped"`                                       | `service_check_service.py:76-78`   |
| passed, nothing started      | `"ok"`                                            | `service_check_service.py:102-103` |
| passed, some started         | `"started:<tokens started, joined ','>"`          | `"started:<scopes>"`, below        |
| failed                       | no `handler_result`: no handler of the stage runs | the reference raised               |

Naming the started services in place of their scopes is a registered deviation,
`decision:running-environments/resource-provisioning/service-precondition-policy`: the check starts services, never a
scope. The whole outcome, satisfied, started with the provider and target of each start, the failure, and that started
services are left running, is the stage's `service_check` event ([events.md](./events.md)). `--dry-run` runs no check;
[preview.md](./preview.md) shows what it would do.
