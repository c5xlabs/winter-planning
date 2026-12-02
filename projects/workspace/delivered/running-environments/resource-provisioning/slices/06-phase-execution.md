---
name: phase-execution
external: github:paul-gross/winter#437
depends-on:
  - handler-launch
  - plan-build
---

# Running a plan's phases with their failure boundaries

Adds `execute::run`, `Executed`, and `Scopes` of [execution.md](../spec/execution.md): the phases in order, each stage's
steps and legs, the scope environment computed once per scope, the failure boundaries of each action, the preconditions,
the phases left unattempted, the missing environments reported last, and a sink that cannot write. `Scopes::launch`
takes `compute`'s own inputs, so running handlers needs nothing of `epic:running-environments/service-orchestration`;
`run` lands with an `interrupts: &Interrupts` argument where execution.md, Domain, gives `dispatch`, and
`required-service-check` replaces it with `dispatch`, from which `run` then reads the `Interrupts`. No provider is
called here. Delivers the apply, destroy, reset, clean, precondition, and environment bullets of
`product:preparation-partial-results` and `engineering:provision-failure-boundaries`, under
`decision:running-environments/resource-provisioning/partial-run-reporting`,
`decision:running-environments/resource-provisioning/missing-environment-outcome`,
`decision:running-environments/resource-provisioning/shared-cleanup-policy`, and
`decision:running-environments/resource-provisioning/handler-environment`, each a registered deviation.

## Change

- `provision/execute.rs` gains `run`, `Executed`, and `Scopes` with `new` and `launch`, over `ports`, `interrupts`,
  `workspace`, `diagnostics`, and the scope: `compute` with `Consumer::Launch` of consumers.md on the first call for a
  scope, before the first command of its first acting leg, and the kept result for every later handler of that scope; a
  phase or stage with no acting step computes nothing.
- Per phase, Phases of execution.md: `Started`; `EnvMissing` when `<root>/<env>` has gone; per stage `SubtargetStarted`,
  `NoHandlers` for a stage with no step, each step's notice as `HandlerWarn`, each leg through `handler-launch`, then
  `HandlerResult`; a failed destroy leg of a reset's `[destroy, apply]` ends the handler; `Finished` with status,
  `aborted_at`, `stop`, and `not_attempted`.
- Failure boundaries of execution.md: a failed apply, destroy, or reset leg stops its phase; under clean the stage's
  later handlers and the later stages still run and the phase ends `Error`; the status follows the action of the failed
  leg.
- Preconditions: `<root>/<env>/<project>` missing is `ProjectWorktreeMissing` under apply, destroy, and reset, and a
  handler failure under clean; a scope whose `compute` is `Err` is `Precondition::Scope` and no handler of it starts.
- After a phase: a Workspace phase not `Ok` makes every Env phase `NotAttempted::WorkspacePhase`; a precondition other
  than `EnvMissing` makes every later phase `NotAttempted::EarlierPrecondition`; each unattempted phase writes its own
  `Started` and `Finished`.
- After the last phase, each Env phase of `Plan.missing` writes `Started` and `Finished` with `EnvMissing`.
- A sink `Err` drops the running command's output, starts nothing later, writes nothing more, and answers
  `Executed::Stopped`.
- Nothing calls `run` until `provision-commands`, so `run`, as `run_provision`, since lib.rs already exports a `run`,
  and `Executed` and `Scopes` are `pub` and re-exported by name from `lib.rs` for their tests, as destroy.md's
  Visibility paragraph gives for its entries.
- No effect is rolled back. A stage whose `required` is not empty runs no check until `required-service-check` lands; no
  caller hands `run` such a plan before then.
- The re-export is permanent. Every type the re-exported items' signatures name is `pub` with them, with the fields it
  exposes, and is re-exported here or by the earlier slice that adds it.

## Acceptance

- Unit tests with a recording program port and a recording sink, over plans from `plan::build`: a full chain over one
  env writes `started`, three `subtarget_started`, the handlers' events, and `finished` with status `ok`, in the order
  of execution.md, Phases.
- Unit tests of boundaries: a failed resource apply gives `aborted` at `resource`, no data handler runs, and
  `not_attempted` lists the data handlers; a failed destroy gives `error`; a reset whose destroy leg fails runs no apply
  leg; under clean a failed resource handler leaves the next handler and the data stage run, and the phase ends `error`.
- Unit tests of environments: a failed handler in `alpha` leaves `beta` run; a failed Workspace phase makes `alpha` and
  `beta` `not_attempted` with that cause, each with its own `started` and `finished`; an unrecorded env is
  `Precondition::Scope` and later phases are `EarlierPrecondition`.
- Unit tests of `project`: a missing `<root>/alpha/api` stops an apply phase with `ProjectWorktreeMissing` before any
  command of that handler, and under clean fails only that handler.
- A unit test with a missing env in `Plan.missing`: its `started` and `finished` with kind `precondition` come after
  every other phase, and the present env still ran.
- Unit tests of `Scopes`: two handlers of `alpha` and one of `beta` compute `alpha` and `beta` once each, as a recording
  lookup shows; a plan whose only steps have no legs runs no lookup.
- A unit test: a sink failing on `execution_output_line` lets the running command end, starts nothing after it, and
  answers `Stopped` with the sink's ending.
- `cargo dev gate slice` exits 0.

## Out of scope

- The required-services check and `impl ScopeEnvs for Scopes`: `required-service-check`.
- The interrupt: `run-interrupts`.
- Refusing a run whose every selected env is missing: `provision-commands`.
