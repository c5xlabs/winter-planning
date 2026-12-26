---
name: take-up-sentinels
external: github:c5xlabs/winter-fleet#3104
depends-on:
  - sentinel-credential
  - run-one-event
code:
  - blizzard/src/winter_fleet/runner/loop/tick.py::_tick
  - blizzard/src/winter_fleet/runner/lifecycle/fill.py::BindingFill
  - blizzard/src/winter_fleet/runner/lifecycle/model.py::free_slots
  - blizzard/src/winter_fleet/runner/harness/transcript.py::NormalizedTurn
---

# Take up sentinels, and prove the first path

Adds the step that asks the hub for sentinels and starts their drivers, sends each turn as it happens, and proves the
path on a real hub and runners. Delivers `product:runner-volunteers`, the counting and the first half of
`engineering:sentinel-throttle` in `product:runner-limits`, `engineering:turns-streamed`, and
`product:acts-within-access` from end to end. Spec [Taking up a sentinel](../spec/runner.md#taking-up-a-sentinel) and
[The session](../spec/runner.md#the-session). Behind the flag, which stays off: with it off the step makes no call.

## Change

- The `Sentinels` step runs between Fill and Advance, behind the gate Fill asks, and takes until nothing is offered.
- `take` lists only harnesses with a sentinel launch; with none the step does nothing.
- With no usable hub client the step takes nothing, and the runner's status says why.
- Counted sentinels use agents, for Fill as for the step. Others use none.
- The driver reads turns through the harness's own transcript source and sends each as it ends, whatever
  `transcripts.ship` says. Turns not accepted wait in the runner's store and are sent again for a day, after a restart
  too.
- `blizzard-mock`'s Claude Code can be scripted to run `winter hub` commands, stall, and fail to start as a sentinel.
- Adds a service suite that starts its hub with the `sentinels` and `project-access` overrides on. The default suites
  stay as they are.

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
- With `transcripts.ship` off, a sentinel's turns reach the hub while its turn is still running
  (`blizzard:component-test-scoped`).
- A hub that is down delays neither the session nor its close of the event, and every turn arrives once it is back,
  after a restart too (`blizzard:component-test-scoped`).
- A routine raises two proposals; a sentinel accepts the first and leaves the second, in two conversations one after the
  other, and stops. The chunk made shows its person, and its acts show the sentinel (`blizzard:service-test-scoped`).
- The same sentinel, whose identity reaches one project, is refused an act its role lacks and an act in another project
  (`blizzard:service-test-scoped`).
- A runner killed after its sentinel accepted a proposal: the proposal stays accepted, another runner goes on with the
  next event, and the first, back again, is refused (`blizzard:service-test-scoped`).
- An event that stalls is stopped at its limit and the next one starts (`blizzard:service-test-scoped`).
- Five events wait through an expired sign-in and all run once it is renewed (`blizzard:service-test-scoped`).
- A session that reports a shell never starts (`blizzard:service-test-scoped`).

## Out of scope

- Turning the flag on: `turn-sentinels-on`.
- The rest of the proof: `prove-the-whole-path`.
