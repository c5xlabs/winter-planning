---
name: check-claims
external: github:c5xlabs/winter-fleet#3078
depends-on:
  - accountable-record
  - step-starts
code:
  - blizzard/src/winter_fleet/hub/domain/execution/claim.py::ClaimAdmission
  - blizzard/src/winter_fleet/hub/domain/execution/claim.py::ClaimDeniedDependency
  - blizzard/src/winter_fleet/hub/api/fleet.py::peek_matched_queue
---

# The start check, at a claim

Asks, before a runner takes a chunk, whether its person still belongs to the tenant. It builds `StartCheck` and the
first two rows of [work.md](../spec/work.md) §Starting a step for `product:checked-at-start`,
`engineering:start-time-grant`, and `engineering:start-check-warns-first`. The hub composes it to log only
(`decision:access-model/landing`).

## Change

- `StartCheck.judge` reads the person's membership and grants inside the caller's transaction. A missing membership is
  the only refusal; otherwise it answers the reach the step starts with.
- A runner's claim is judged after its prerequisites, and a refused one answers `claim-dependency`. A chunk whose person
  has left is offered by none of the peeks and holds no runner's place in the queue.
- A start the check judges writes its person on the `step_starts` row.
- While the check only logs, the chunk is still offered, the claim goes ahead, and one `start-unattributed` event a day
  names the chunk and why.

## Acceptance

- Built to enforce, it refuses a claim for a person who has left and admits one who lost every verb; built to log, it
  admits both and writes one event for the first, however often it is claimed that day. Verify with
  `blizzard:component-test-scoped`.
- A visit with a live start is not judged again. Verify with `blizzard:component-test-scoped`.
- A removal and a claim at once end with the claim refused or the step started while the person was a member. Verify
  with `blizzard:postgres-uow-concurrency`.
- The event kind joins its census and the observability page. Verify with `blizzard:unit-test-scoped`.
- A released runner takes the refusal as "not now". Verify with `blizzard:service-test-scoped`.
