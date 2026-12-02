# Provision plan

What one invocation of `provision` or `clean` will do, decided once before anything runs: the stages, the named handler,
the phases and their scope, each handler's action legs and notices, and the required services of each stage. Preview
([preview.md](./preview.md)) renders the plan and execution ([execution.md](./execution.md)) runs it, so both read one
definition (`engineering:provision-plan-authority`). Building it starts no program and reads nothing but the loaded
configuration. `Handler`, `Request`, and `ProvisionCommandError` are [commands.md](./commands.md)'s. Reference locations
are paths under `tools/winter-cli/src/winter_cli/` of the `winter-workspace` repository at `b57b020`.

## Domain

```rust
// crates/core/src/provision/plan.rs — pure; engineering:provision-plan-authority
pub struct Selector { pub scope: HandlerScope, pub name: String }
pub fn selector(text: &str) -> Result<Selector, ProvisionCommandError>;

pub struct ServiceToken { pub scope: String, pub service: String }   // "<scope>/<service>"; scope "workspace" or an env

pub enum PhaseScope { Workspace, Env(String) }
pub struct Plan {
    pub action: Action,
    pub stages: Vec<Stage>,          // Stages below; the same list for every phase
    pub phases: Vec<Phase>,          // the Workspace phase, when there is one, first; then the Env phases
    pub envs: Vec<String>,           // the selected names that exist (commands.md, Running, step 4); no missing one
    pub missing: Vec<Phase>,         // the Env phases of the missing names, in Selection order; never run
                                     // (execution.md, Missing environments)
    pub service_check: CheckMode,    // commands.md, Request
    pub handlers: Vec<Handler>,      // every parsed handler, in stage then declaration order; Step.handler indexes it
}
pub struct Phase { pub scope: PhaseScope, pub stages: Vec<StagePlan> }   // one StagePlan per Plan.stages entry
pub struct StagePlan { pub stage: Stage, pub steps: Vec<Step>, pub required: Vec<ServiceToken> }
pub struct Step {
    pub handler: usize,              // index into Plan.handlers
    pub notice: Option<Notice>,
    pub legs: Vec<Action>,           // the actions run, in order; empty: the handler runs nothing
}
impl Step { pub fn acting(&self) -> bool { !self.legs.is_empty() } }
pub enum Notice {
    NoDestroy,                       // "no destroy command declared — skipping"
    NoClean,                         // "no clean command declared — skipping"
    ResetDegraded,                   // "no reset or destroy command declared — degrading to apply"
    SharedSkipped,                   // "workspace-scope handler shared by every environment — skipped; select it
                                     //  with --name workspace.<name>", or "… it has no name, so no selector reaches
                                     //  it" for an unnamed handler
}

// Whether this plan holds the Workspace phase (Phases, below)
pub enum Shared {
    Run,                             // provision and clean
    Omit,                            // no Workspace phase; each SharedSkipped step it would hold is put, in the same
                                     // order, at the head of its stage in every Env phase
}
pub fn build(handlers: &[Handler], request: &Request, shared: Shared, selector: Option<&Selector>, envs: &[String],
    missing: &[String])
    -> Result<Plan, ProvisionCommandError>;
```

## Interfaces

### Selector

```text
# reference: modules/provision/provision_service.py:519-554, manifest.py SELECTOR_SCOPE_TOKENS
text       split at the first "."; no ".", or an empty part on either side -> SelectorShape
scope      "workspace" -> Workspace, "feature" -> Environment, "worktree" -> Worktree; else SelectorScope
match      the one handler of that scope whose `name` is the rest, in any stage; none -> SelectorUnmatched
           the rest may hold "."; only the first "." splits
stage      with --stage given and the handler's stage another -> SelectorStage
every refusal comes before any phase, so no selected handler runs (product:targeted-resource-actions)
```

### Stages

```text
# reference: modules/provision/provision_service.py:243-253,478-487
--name        the selected handler's stage alone
--seed        [resource, data], action apply
--stage S     [S]
otherwise     CHAIN: dependency, resource, data
```

### Phases

```text
# decision:running-environments/resource-provisioning/shared-cleanup-policy
# product:declared-cleanup-scope, product:ordered-preparation
Workspace phase   at most one per invocation, before every Env phase: the workspace-scope handlers of Plan.stages,
                  each stage in turn, so every one of them runs before any environment's handler and at most once,
                  however many environments are selected
Env phase         one per selected env, in Selection order: that env's feature-environment and feature-worktree
                  handlers of Plan.stages

registered deviation, shared-cleanup-policy: the reference runs every handler, workspace scope included, once per
selected environment, so N environments ran a workspace-scope apply N times and an environment target alone ran its
destroy, reset, or clean (modules/provision/handler.py:82-92, provision_service.py:268-272)
```

`Shared::Omit` drops the Workspace phase the table gives; `ws destroy`'s teardown builds with it (teardown.md).

| Request                              | Workspace phase                                                                                                                                                                | Env phases                            |
| ------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------- |
| `--name workspace.<n>`, any action   | one step: that handler, with its action's legs                                                                                                                                 | none                                  |
| `--name feature.<n>`, `worktree.<n>` | none                                                                                                                                                                           | each: one step, that handler          |
| apply, no `--name`                   | every workspace-scope handler of the stages; absent when there is none                                                                                                         | every env- and worktree-scope handler |
| destroy, reset, clean, no `--name`   | every workspace-scope handler the stages select for the action (Action legs, the clean filter), each a step with notice `SharedSkipped` and no legs; absent when there is none | every env- and worktree-scope handler |

### Ordering

```text
# product:ordered-preparation; reference: modules/provision/provision_service.py:89-127,556-567
within one stage of a phase: workspace, then feature-environment, then feature-worktree, then Handler.index
the reference's second key, project source before extension, has one value (decision:workspace-provision-handlers)
```

### Action legs

```text
# product:targeted-resource-actions; reference: modules/provision/provision_service.py:461-474,605-810
apply      [apply]
destroy    destroy declared -> [destroy]
           else                -> notice NoDestroy, []
reset      reset declared   -> [reset]
           destroy declared -> [destroy, apply]; a failed destroy leg ends the handler, and apply is not run
           else                -> notice ResetDegraded, [apply]
clean      clean declared   -> [clean]
           else, the handler named by --name -> notice NoClean, []
           else                -> not selected: the stage holds no step for it, and a stage left with none is empty
an empty stage is kept, so the run reports it (events.md, no_handlers)
```

### Required services

```text
# product:required-service-preconditions, engineering:provision-service-seam
# reference: modules/provision/service_check_service.py:67-81,128-143
required    empty for every stage when service_check is Off (ws destroy's teardown: the reference passes
            no_service_check=True, destroy_service.py:488-491), so no check runs and no ServiceCheck is written
            otherwise, of a StagePlan: the distinct tokens of the required_services of its acting steps'
            handlers, in step order, each handler's in declaration order
            a step that runs nothing contributes none: registered deviation,
            decision:running-environments/resource-provisioning/required-service-validation: the reference also checks
            for a destroy run's handler that has no destroy (provision_service.py:294-297 filters for clean alone)
validation  at build, under CheckMode::Run alone, every token of every phase, in phase, stage, step, then token order;
            the first fault -> ProvisionCommandError::ServiceToken naming the handler, the token, and the fault
    shape   split at the first "/"; no "/", or an empty part -> Shape
    scope   Env phase:       "workspace", or the phase's env; any other -> OtherEnv
            Workspace phase: "workspace" alone; an env -> EnvInWorkspacePhase
            registered deviation, shared-cleanup-policy: the phase belongs to no single environment, so a token
            naming one has nothing to resolve against; the reference accepted it when that env was the target
registered deviation, decision:running-environments/resource-provisioning/required-service-validation: the reference
refuses a token when its stage's check is reached, after earlier stages and environments ran; here a token fault refuses
the invocation before any phase
Bypass, Off          no token is validated, as the reference returns "skipped" before it validates
                     (service_check_service.py:76-78)
```
