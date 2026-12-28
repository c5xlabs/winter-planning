---
name: check-hub-steps
external: github:c5xlabs/winter-fleet#3119
depends-on:
  - check-next-step
code:
  - blizzard/src/winter_fleet/hub/domain/delivery/reconcile.py::FlowLineReconciler
  - blizzard/src/winter_fleet/hub/domain/delivery/flows.py::FlowLine
---

# The start check, at a step the hub runs

Judges a delivery before the hub begins it, and lets others pass one that waits. It builds the hub-step row of
[work.md](../spec/work.md) §Starting a step for `product:checked-at-start`.

## Change

- A chunk whose person has left is not submitted. One already in the line whose visit has had no turn takes none and is
  not eligible, so those behind it pass.
- A visit that has had a turn goes on to its end, under a submission that replaced its first one too.
- The line shows a passed submission as `passed-over`, a released state, and never as next, in the reason a chunk gives
  for standing where it does too.

## Acceptance

- Built to enforce, a waiting submission is passed and takes its turn once its person is back; one with a turn behind it
  finishes. Verify with `blizzard:component-test-scoped`.
- The line's order is unchanged while everyone belongs to the tenant, and when the check only logs. Verify with
  `blizzard:unit-test-scoped`.
