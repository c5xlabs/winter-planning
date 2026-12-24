---
name: take-up-sentinels
depends-on:
  - survive-stop-and-restart
code:
  - blizzard/src/winter_fleet/runner/loop/tick.py::_tick
  - blizzard/src/winter_fleet/runner/lifecycle/fill.py::BindingFill
  - blizzard/src/winter_fleet/runner/lifecycle/model.py::free_slots
---

# Take up sentinels in the tick

Adds the step that asks the hub for sentinels and starts their drivers. Delivers the first half of
`engineering:sentinel-throttle`, with `product:runner-volunteers` and the counting in `product:runner-limits`. Spec
[runner.md](../spec/runner.md#taking-up-a-sentinel). Behind the flag: with it off the step makes no call.

## Change

- The `Sentinels` step runs between Fill and Advance, behind the gate Fill asks, and takes until nothing is offered.
- `take` lists only harnesses with a sentinel launch; with none the step does nothing.
- With no usable hub client the step takes nothing, and the runner's status says why.
- Counted sentinels use agents, for Fill as for the step. Others use none.

## Acceptance

- A runner whose subscription has nothing left, whose schedule or budget declines, or that is paused makes no `take`
  (`blizzard:component-test-scoped`).
- Limited to two agents with counted sentinels, it takes none while it works two chunks and fills one chunk while it
  runs a sentinel; uncounted, it runs one beside two chunks (`blizzard:component-test-scoped`).
- With no `sentinels` entry, or the flag off, it never calls `take` (`blizzard:component-test-scoped`).
- A harness with no sentinel launch is never listed (`blizzard:component-test-scoped`).
- A runner whose host has no hub client, or an older one, never calls `take` and shows the reason
  (`blizzard:component-test-scoped`).
- A runner with no workspace runs a sentinel against the mock hub (`blizzard:service-test-scoped`).
