---
name: plan-build
external: github:paul-gross/winter#434
depends-on:
  - module-scaffold
---

# Building the provision plan

Adds `plan::build` and `plan::selector` of [plan.md](../spec/plan.md) with every type its Domain gives: the selector,
the stages, the Workspace and Env phases, the ordering within a stage, each handler's action legs and notice, and the
required services of each stage with their validation. The plan is the one definition preview and execution read, built
from the loaded configuration alone and starting no program (`engineering:provision-plan-authority`). Delivers the
chain, ordering, and seed bullets of `product:ordered-preparation`, the action and selector bullets of
`product:targeted-resource-actions`, the clean-filter and shared-effect bullets of `product:declared-cleanup-scope`, and
the token-validation bullet of `product:required-service-preconditions`, under
`decision:running-environments/resource-provisioning/shared-cleanup-policy` and
`decision:running-environments/resource-provisioning/required-service-validation`, each a registered deviation.

## Change

- `provision/plan.rs` holds `Selector`, `selector`, `ServiceToken`, `PhaseScope`, `Plan`, `Phase`, `StagePlan`, `Step`,
  `Notice`, `Shared`, and `build`, pure.
- `selector` splits at the first `.` and maps `workspace`, `feature`, and `worktree` to the three scopes; `build`
  resolves it to the one handler of that scope and name in any stage, and refuses a stage other than `--stage`.
- Stages follow plan.md, Stages: the named handler's stage, `--seed` as resource then data with apply, `--stage`, or
  `CHAIN`.
- Phases follow plan.md, Phases: at most one Workspace phase, first, serving every present env; one Env phase per
  present env in Selection order; destroy, reset, and clean without `--name` give each workspace-scope handler a
  `SharedSkipped` step with no legs; `Shared::Omit` drops the Workspace phase and puts those steps at the head of their
  stage in every Env phase.
- Legs follow plan.md, Action legs, with the `NoDestroy`, `NoClean`, and `ResetDegraded` notices; a handler with no
  `clean` is not selected by clean unless `--name` names it; an empty stage is kept.
- Required services follow plan.md, Required services: the distinct tokens of acting steps, none under `CheckMode::Off`,
  and under `CheckMode::Run` alone the validation of every token in phase, stage, step, then token order, the first
  fault refusing with `ProvisionCommandError::ServiceToken`.
- `Plan.missing` holds the Env phases of the missing names, never run.
- Nothing calls `build` or `selector` until `phase-execution` and `provision-commands`, so both, and every type their
  signatures name, are `pub` and re-exported by name from `lib.rs` for their tests, as destroy.md's Visibility paragraph
  gives for its entries: `Plan` as `ProvisionPlan` and `Step` as `ProvisionStep`, since lib.rs already exports restack's
  `Plan` and checkout's `Step`; `build` as `build_plan` and `selector` as `parse_selector`; `Selector`, `ServiceToken`,
  `PhaseScope`, `Phase`, `StagePlan`, `Notice`, and `Shared` by their own names.
- The re-export is permanent. Every type the re-exported items' signatures name is `pub` with them, with the fields it
  exposes, and is re-exported here or by the earlier slice that adds it.

## Acceptance

- Unit tests of `selector`: `db` and `workspace.` are `SelectorShape`; `infra.db` is `SelectorScope`; `feature.a.b`
  names the handler `a.b`; an unknown name is `SelectorUnmatched`; a resource handler under `--stage data` is
  `SelectorStage`.
- Unit tests of stages: `--name` gives the handler's stage; `--seed` gives resource then data with action apply;
  `--stage data` gives data; no option gives the chain.
- Unit tests of phases over envs `alpha` and `beta`: apply runs each workspace-scope handler once, in a Workspace phase
  before both Env phases; destroy without `--name` gives that phase `SharedSkipped` steps with no legs, the unnamed
  handler's notice saying no selector reaches it; `--name workspace.db --destroy` gives one Workspace step and no Env
  phase; `--name feature.app` gives no Workspace phase; `Shared::Omit` gives no Workspace phase and the skipped steps at
  the head of each Env stage.
- A unit test of ordering: workspace, then feature-environment, then feature-worktree handlers, each in declaration
  order, within one stage.
- Unit tests of legs: reset with `reset` is `[reset]`; with only `destroy` it is `[destroy, apply]`; with neither it is
  `[apply]` with `ResetDegraded`; destroy without `destroy` is `NoDestroy` and no legs; clean skips a handler without
  `clean`, and gives `NoClean` with no legs when `--name` names it; a stage left with no step stays in the plan.
- Unit tests of required services: two handlers requiring `alpha/db` give one token; a destroy step with no legs adds
  none; `CheckMode::Off` gives none; under `Bypass` a malformed token is not refused; under `Run`, `db` is `Shape`,
  `beta/db` in `alpha`'s phase is `OtherEnv`, `alpha/db` in the Workspace phase is `EnvInWorkspacePhase`, and of two
  faults the one in the earlier phase is reported.
- `cargo dev gate slice` exits 0.
