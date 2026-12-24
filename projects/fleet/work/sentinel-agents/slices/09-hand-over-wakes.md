---
name: hand-over-wakes
depends-on:
  - take-a-sentinel
code:
  - blizzard/src/winter_fleet/runner/hub/client.py::IHubClient
---

# Hand over each event once

Adds the start and close of a wake, with its time limit, and the answer that hands over the next one. Delivers the rest
of `engineering:wake-queue` and the hub half of `product:event-time-limit`; shaped by
`decision:sentinel-agents/handed-over-once`. Spec [wakes.md](../spec/wakes.md#the-life-of-a-wake) and
[Cut short](../spec/wakes.md#cut-short). Behind the flag.

## Change

- Adds `/started` and `/closed`. A started wake never goes back to the queue.
- `closed` answers the next wake, or why to stop. Each call sent again is given its first answer.
- A wake is closed as finished, or cut short by its limit, a lost runner, the subscription, or removal.
- Removing a sentinel ends its running conversation at once and drops its queue.
- The mock hub and runner gain the same calls.

## Acceptance

- Five queued wakes are handed over in order, one at a time, to one conversation (`blizzard:component-test-scoped`).
- A wake whose runner is lost before `started` is offered again in its place; after `started` it is closed as
  `runner-lost` and never offered (`blizzard:component-test-scoped`).
- `started` and `closed` sent twice change nothing the second time and answer the same
  (`blizzard:component-test-scoped`).
- Pausing the sentinel, or removing its person, lets the wake in hand close and then answers the matching stop
  (`blizzard:component-test-scoped`).
- A conversation keeps its definition's version when the definition changes, and the next one has the new version
  (`blizzard:component-test-scoped`).
- Every window in these units is swept (`blizzard:crash-sweep-ci`), and the mock agrees
  (`blizzard-mock:unit-test-scoped`).
