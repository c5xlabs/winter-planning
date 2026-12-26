---
name: session-separation
external: github:c5xlabs/winter-fleet#3083
depends-on:
  - acts-on-hub-nodes
code:
  - blizzard/src/winter_fleet/runner/store/schema.py::leases
  - blizzard/src/winter_fleet/runner/lifecycle/session.py::SessionResolver
  - blizzard/src/winter_fleet/runner/lifecycle/spawn.py::Spawner
---

# Never resume across a change of access

Records on each lease whether its step acts on the hub, and opens a fresh session where the one it would resume differs.
It is the runner half of `engineering:hub-steps-apart`, for the chunk that changes graph, which the mint cannot see.
Spec [Graph nodes](../spec.md#graph-nodes).

## Change

- `leases` holds `acts_on_hub`, false on existing rows, taken from the envelope's node.
- Resolving a plain, named, or node session skips one opened under the other value, and starts fresh as it does when
  none is found.
- While the flag is off the envelope carries false everywhere, so no session is skipped.

## Acceptance

- Each form of resume starts fresh when the value differs and resumes when it matches (`blizzard:unit-test-scoped`).
- A chunk migrated from a graph of builders to a node that acts on the hub opens a new session, and one migrated back
  does too (`blizzard:component-test-scoped`).
- The runner's migration and store contract pass (`blizzard:store-contract`).
