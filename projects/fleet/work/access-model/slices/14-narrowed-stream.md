---
name: narrowed-stream
external: github:c5xlabs/winter-fleet#3017
depends-on:
  - one-gate
code:
  - blizzard/src/winter_fleet/foundation/events/broker.py::EventBroker
  - blizzard/src/winter_fleet/foundation/events/broker.py::Subscriber
  - blizzard/src/winter_fleet/hub/events/broker.py::EventBroker
  - blizzard/src/winter_fleet/hub/events/project_lens.py::ProjectLens
  - blizzard/src/winter_fleet/hub/api/events.py::events_stream
---

# Live updates keep to the caller's projects

Delivers each live update only to subscribers who reach a project it touched. It builds
[visibility.md](../spec/visibility.md) §Live stream for `product:no-project-leaks` and `engineering:area-in-the-store`,
and the ending of streams in [reach.md](../spec/reach.md) §Granting.

## Change

- A frame carries the projects it touches, or that it is the tenant's alone. Live delivery and replay apply the same
  test.
- A narrowed subscriber's event ids are random cursors; a tenant-wide one keeps the numeric ids. A number sent by a
  narrowed one is an unknown id.
- Every publisher of a queue or flow change names the projects it touched. A narrowed subscriber's payload names no
  runner and carries no row number.
- The broker registers a stream under its user, its identity, and its credential, then reads the reach again. A
  committed change to a person's grants ends that person's streams, so the client reconnects with its new reach.
- `?project=` stays a filter on top. The runner's own stream is unchanged.

## Acceptance

- For every frame type, the hub publishes the projects [visibility.md](../spec/visibility.md) §Live stream names, a
  queue change names each project whose chunk moved, and meeting a dependency sends an update for each dependent. Verify
  with `blizzard:component-test-scoped`.
- A subscriber to `winter` receives nothing while `blizzard`'s chunks move, live and on replay, receives a `winter`
  queue move, and sees no numeric id and no runner. Verify with `blizzard:component-test-scoped`.
- A narrowed subscriber that sends any number gets the same replay. Verify with `blizzard:component-test-scoped`.
- Changing a person's grant ends their open streams and nobody else's, one that was still opening included. Verify with
  `blizzard:component-test-scoped`.
- The payloads of the live contract are unchanged. Verify with `blizzard:sse-contract`.
