---
name: sentinel-event-frames
external: github:c5xlabs/winter-fleet#3199
depends-on:
  - seat-states
  - sentinel-credential
  - sentinel-reports
code:
  - blizzard/src/winter_fleet/foundation/hub_event_types.py::HubEventType
  - blizzard/src/winter_fleet/hub/events/broker.py::EventBroker
---

# Live frames for sentinels

Tells open pages when a sentinel changes or speaks. Delivers the live half of `product:every-turn-recorded` and
`product:manage-sentinels`. Spec [surfaces.md](../spec/surfaces.md#http). Behind the flag.

## Change

- Adds `sentinel-changed` and `sentinel-turns` to the hub's event stream, published after the write they tell of.
- `touches` gains `AllOf(area)`. Each frame goes only to a subscriber who sees the whole area: the identity's for
  `sentinel-changed`, the conversation's for `sentinel-turns`. `sentinel-turns` carries no text.

## Acceptance

- A change of standing, queue, wake, conversation, or report sends `sentinel-changed` once
  (`blizzard:component-test-scoped`).
- A subscriber granted only `winter` receives neither frame for a tenant-wide sentinel
  (`blizzard:component-test-scoped`).
- The frames join the stream contract as additions (`blizzard:sse-contract`, `blizzard:compat`).
