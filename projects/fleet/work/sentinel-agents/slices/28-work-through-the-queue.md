---
name: work-through-the-queue
depends-on:
  - sentinel-driver
code:
  - blizzard/src/winter_fleet/runner/lifecycle/session.py::rotation_breach
  - blizzard/src/winter_fleet/runner/throttle/gate.py::ThrottleGate
---

# Work through a queue within limits

Lets one conversation handle event after event, until the queue, a limit, or its own size ends it. Delivers the
between-events half of `engineering:sentinel-throttle`, `product:runner-limits`, and `product:bounded-conversation`.
Spec [runner.md](../spec/runner.md#taking-up-a-sentinel). Nothing starts a driver yet.

## Change

- The driver resumes the session with the next wake. Before each it asks the runner's throttle gate and the session's
  rotation bounds.
- A decline or a brake gives the sentinel up whatever `on_decline` says, and the offered wake goes back to the queue.
  Rotation ends the conversation and leaves the queue to the next one.
- Compaction follows the session's setting inside the harness.

## Acceptance

- Three queued events run in one session, one after another, and it then ends as `queue-empty`
  (`blizzard:component-test-scoped`).
- A runner that goes over its pace during the first finishes it and ends `held-back`, with two events queued and
  `on_decline = "hold"` set (`blizzard:component-test-scoped`).
- A session past its bound rotates after the event in hand and never during it (`blizzard:component-test-scoped`).
- `compaction_window` reaches each harness's sentinel launch (`blizzard:unit-test-scoped`), and an event that passes it
  is compacted and carried on (`blizzard:manual-autocompact-window`).
