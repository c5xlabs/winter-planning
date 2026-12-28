---
name: check-next-step
external: github:c5xlabs/winter-fleet#3119
depends-on:
  - check-claims
code:
  - blizzard/src/winter_fleet/hub/domain/execution/apply.py::ApplyService
  - blizzard/src/winter_fleet/hub/api/fleet.py::get_envelope
  - blizzard/src/winter_fleet/hub/domain/chunk/model.py::RouteReleaseCause
  - blizzard/src/winter_fleet/hub/domain/operations/restart.py::RestartService
  - blizzard/src/winter_fleet/hub/domain/delivery/reconcile.py::FlowLineReconciler
---

# The start check, at the next step

Judges each runner step after the first, and lets go of the chunk or holds it when its person has left. It builds the
next-step and hub-move rows of [work.md](../spec/work.md) §Starting a step, and their letting go and holding, for
`product:checked-at-start`.

## Change

- The finished step is always recorded. When the next may not start, the hub releases the route with cause `person-left`
  and answers `migrated`.
- When the next step or the last is a shell step, the hub keeps the route and environment and answers `next` with no
  envelope. Reading the envelope answers 409 `person-left` while the check still refuses, and the flow driver judges the
  chunk again on each pass and as soon as its person changes or is back.
- A replayed completion gets the same answer again. A gate or hub step that comes next leaves the reply as today.
- `blizzard-mock`'s hub can give the withheld envelope and its 409.

## Acceptance

- Built to enforce, a completion whose person has left records its transition and lets go, holds when a shell step is on
  either side, and answers a replay alike; built to log, it goes on to the next step. Verify with
  `blizzard:component-test-scoped`.
- A chunk whose visit has no recorded start and whose person is a member gets its envelope, and so does any chunk while
  the check only logs. Verify with `blizzard:component-test-scoped`.
- After a landing, a bounce, or a restart moves a held chunk onto a runner step, the same two answers follow. Verify
  with `blizzard:component-test-scoped`.
- A running step finishes, its runner releases the environment or keeps it as above, and the held chunk goes on once its
  person is back. Verify with `blizzard:service-test-scoped`.
- A crash inside the transition leaves it whole or absent. Verify with `blizzard:crash-sweep-ci`.
- The mock hub gives both answers. Verify with `blizzard-mock:unit-test-scoped`.
