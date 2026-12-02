---
name: teardown-run
external: github:paul-gross/winter#442
depends-on:
  - handler-declarations
  - provision-preview
---

# The provision run `ws destroy` calls

Adds `provision::teardown`, `Teardown`, and `StageEnd` of [teardown.md](../spec/teardown.md), Domain and Flows: the
`[provision]` parse, then per stage, data then resource, a plan built with action `Destroy`, that stage,
`CheckMode::Off`, `Shared::Omit`, and the env alone, run through `execute::run`, or `preview::run` under `dry_run`, with
one `Scopes` for both stages. No service is checked or started, workspace-scope handlers never run, dependency is never
destroyed, and a failed data stage does not stop the resource stage. Delivers the data-then-resource and continue
bullets of `product:resource-teardown-integration` and the teardown half of `engineering:provision-effect-ownership`,
under `decision:running-environments/resource-provisioning/shared-cleanup-policy`, a registered deviation.

## Change

- `provision/teardown.rs` holds `teardown`, `Teardown`, and `StageEnd`; `teardown` takes a `DispatchPorts` argument,
  `dispatch`, and hands it to `execute::run` or `preview::run`, which read no provider through it under
  `CheckMode::Off`; `teardown` is `pub` and re-exported by name from `lib.rs` for its tests, as
  `context/architecture/changes.md`, A domain module, gives; no command calls it yet.
- A malformed `[provision]` answers `StageEnd::Config` for data and for resource, and nothing runs.
- Each workspace-scope handler a stage selects is a `SharedSkipped` step at the head of the stage, written as its
  `HandlerWarn`.
- `StageEnd::Ok` when the stage's phase ended `Ok`, else `Status` with its status and `Finished.stop` rendered as
  `<kind>: <message>`; an env whose scope environment cannot be computed is such a stop.
- `ws destroy` does not defer the interrupt, so `teardown` reads no deferred interrupt.
- A sink `Err` answers `Teardown.stopped` with the ending, and the stages not reached are absent.
- The re-export is permanent. Every type the re-exported items' signatures name is `pub` with them, with the fields it
  exposes, and is re-exported here or by the earlier slice that adds it.

## Acceptance

- Unit tests with a recording program port: an env with a data and a resource handler, each declaring `destroy`, runs
  data's destroy, then resource's, and answers `Ok` for both; no dependency handler runs, also one declaring `destroy`.
- A unit test: a failing data `destroy` gives data `Status` with status `error` and still runs resource's.
- A unit test: a workspace-scope resource handler with `destroy` never runs and gives one `shared_skipped` warning.
- A unit test: a resource handler requiring `alpha/db` runs with no provider call and no `service_check` event.
- A unit test: a malformed `[provision]` gives `Config` for both stages and starts no program.
- A unit test: an unrecorded env with an acting handler gives `Status` whose stop is `precondition: …`.
- A unit test: under `dry_run` the events are `plan_handler`s, no program starts, and the `StageEnd`s are those the
  preview answered.
- A unit test with a recording lookup: the env's lookups run once across both stages.
- `cargo dev gate slice` exits 0.

## Out of scope

- Calling `teardown` from `ws destroy`, mapping its events, and the options: `destroy-provision-phase`.
