---
name: queue-interval-wakes
external: github:c5xlabs/winter-fleet#3196
depends-on:
  - take-a-sentinel
code:
  - blizzard/src/winter_fleet/hub/domain/cadence/model.py::Spacing
---

# Wakes on an interval

Adds the wake that only the clock causes. Delivers the interval part of `product:wake-react-stop`; shaped by
`decision:sentinel-agents/interval-wakes`. Spec [wakes.md](../spec/wakes.md#queueing-a-wake). Behind the flag.

## Change

- A project sentinel's interval falls due once for each project its identity can see.
- Adds `sentinel_intervals`. The `sentinels` sweep queues an interval wake when one is due and none waits at that seat.
- A definition with `every` is no longer refused.

## Acceptance

- An hourly sentinel is queued a wake each hour with nothing else happening, and one paused for a week has one wake
  waiting when it is resumed (`blizzard:component-test-scoped`).
- A failure in one tenant's pass does not stop another's, and a pass with nothing due writes nothing
  (`blizzard:component-test-scoped`).
