---
name: queue-timed-wakes
depends-on:
  - queue-event-wakes
code:
  - blizzard/src/winter_fleet/hub/domain/sweeps/names.py::SweepName
  - blizzard/src/winter_fleet/hub/domain/cadence/model.py::Spacing
---

# Wakes on an interval and by hand

Adds the two wakes no event causes. Delivers the interval and by-hand parts of `product:wake-react-stop` and
`product:manage-sentinels`; shaped by `decision:sentinel-agents/interval-wakes`. Spec
[wakes.md](../spec/wakes.md#queueing-a-wake). Behind the flag.

## Change

- Adds the `sentinels` sweep to the roster, every 15 seconds, and `sentinel_intervals`. It queues an interval wake when
  one is due and none waits at that seat.
- A project sentinel's interval falls due once for each project its identity can see.
- Adds `POST /{id}/wakes`, with a project or an earlier wake to look at again.

## Acceptance

- An hourly sentinel is queued a wake each hour with nothing else happening, and one paused for a week has one wake
  waiting when it is resumed (`blizzard:component-test-scoped`).
- A failure in one tenant's pass does not stop another's, and a pass with nothing due writes nothing
  (`blizzard:component-test-scoped`).
- A wake by hand joins the queue behind what waits there; `again` carries the earlier wake's subject; a project sentinel
  without `project` is refused (`blizzard:component-test-scoped`).
