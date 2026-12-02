# Provision teardown

The provision run `ws destroy` starts for one environment before its services stop and its worktrees go: the entry it
calls, what that entry plans and runs, and what it hands back. The position of the phase, `--no-provision-teardown`,
`--strict`, and the mapping of every event to an `InitEvent` are
[destroy.md](../../../../delivered/parallel-workspaces/environment-lifecycle/spec/destroy.md)'s, Per target and
Provision teardown. The options are the ones `engineering:destroy-teardown-options` registers, below. Reference
locations are paths under `tools/winter-cli/src/winter_cli/` of the `winter-workspace` repository at `b57b020`.

## Domain

```rust
// crates/core/src/provision/teardown.rs — product:resource-teardown-integration, engineering:provision-effect-ownership
// Called by env_destroy::destroy, step 7, unless Options.provision_teardown is false, and under --dry-run at step 5
pub fn teardown(ports: &Ports<'_>, env: &ProcessEnv, diagnostics: &mut Diagnostics<'_>, workspace: &Workspace,
    registry: &BTreeMap<String, i64>, name: &str, dry_run: bool, dispatch: &DispatchPorts<'_>,
    sink: &mut ProvisionSink<'_>) -> Teardown;
    // registry: the one destroy.md, Provision teardown, registry, reads at step 7, or step 5 under --dry-run
    // dispatch: the one env_destroy::destroy receives (destroy.md, Domain), handed to execute::run or preview::run;
    // under CheckMode::Off no provider is read through it
pub struct Teardown {
    pub stages: Vec<(Stage, StageEnd)>,   // data, then resource; both always present unless stopped
    pub stopped: Option<Termination>,     // the sink could not write; the stages not reached are absent
}
pub enum StageEnd {
    Ok,
    Status { status: Status, stop: Option<String> },   // destroy.md's ProvisionCause::Status: the status value, and
                                                       // the rendered Finished.stop when the phase stopped early
    Config(String),                       // [provision] not parsed; destroy.md's ProvisionCause::Config
}
```

```rust
// engineering:destroy-teardown-options — destroy.md, Domain, Options gains the two fields this epic registers
pub struct Options {
    pub force: bool, pub dry_run: bool,
    pub provision_teardown: bool,   // false under --no-provision-teardown; destroy.md, Per target, steps 5 and 7
    pub strict: bool,               // --strict; read at step 7, and by the on_env_destroy hooks of step 9
}
// commands/ws/destroy.rs sets both from the ws destroy row of command-surface.md; nested-workspaces' teardown.md,
// Forwarded, sets Forwarded.provision_teardown and Forwarded.strict from them, so each nested child's
// `winter ws destroy <env>` gets --no-provision-teardown and --strict exactly when the parent did
```

## Flows

```text
# reference: modules/workspace/destroy_service.py:280-292,467-511
config     the [provision] parse; a malformed table -> StageEnd::Config for data and for resource; nothing runs
plan       per stage, data then resource: plan::build with Request { patterns: [name], stage: Some(stage),
           action: Destroy, seed: false, name: None, service_check: CheckMode::Off, dry_run },
           Shared::Omit, envs [name], missing [] (plan.md, Phases):
           destroy.md, Per target, step 1, has already found the directory
           # dependency is never destroyed here (product:resource-teardown-integration)
workspace  the plan holds no Workspace phase: each workspace-scope handler the stage selects is a SharedSkipped step
           at the head of the stage, written as its HandlerWarn; workspace-scope handlers never run under ws destroy,
           whatever the stage or option (decision:running-environments/resource-provisioning/shared-cleanup-policy)
run        the Env phase of each stage through execute::run, or preview::run under dry_run, with one Scopes for
           both stages, so the env's lookups run at most once (execution.md, Scope environments)
           a failed data stage does not stop the resource stage: both are attempted, as the reference does
           no service check: CheckMode::Off leaves every stage's `required` empty (plan.md, Required services), so no
           service is started to be torn down and no ServiceCheck is written
end        StageEnd::Ok when the phase ended Ok, else Status with its status and Finished.stop rendered as events.md's
           "<kind>: <message>"
           under dry_run the StageEnds are returned and ignored: destroy.md writes "ok" for provision_teardown_finished,
           writes no ProvisionTeardown error, and never fails the target for them, as the reference ignores the
           preview's result (destroy_service.py:280-292)
interrupt  ws destroy does not defer the interrupt (destroy.md, Per target, interrupt): execution.md, Interrupts, does
           not apply, and SIGINT ends the invocation as runtime.md gives
```

| `destroy.md` reads               | From                                                                                              |
| -------------------------------- | ------------------------------------------------------------------------------------------------- |
| a failure of the provision phase | any `StageEnd` other than `Ok`; with `Options.strict`, `StrictAbort(ProvisionTeardown)`           |
| the events of Provision teardown | the `ProvisionEvent`s of the sink, each mapped as that section gives; `ServiceCheck` never occurs |
| `--no-provision-teardown`        | `teardown` is not called; Service stop still runs (destroy.md, Per target, step 8)                |

Teardown that goes on after a failure, without `--strict`, keeps the failure: the target ends with success false even
when its files are removed (destroy.md, Per target, step 7). No record of a successful provision is read or written.
