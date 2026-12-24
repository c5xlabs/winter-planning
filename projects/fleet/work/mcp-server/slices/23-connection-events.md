---
name: connection-events
depends-on:
  - connection-record
  - chunk-control-tools
  - epic:agent-access
code:
  - blizzard/src/winter_fleet/hub/api/events.py::list_events
  - blizzard/projects/hub-cli/src/diagnostics.rs::feed
---

# Events narrowed to one connection

Adds `actor=connection:con_…` to `GET /api/events` ([Data](../spec.md#data)), extending the filter of
`product:agent-access/attributed-acts` to assistants. Nothing else in the epic waits on it.

## Change

- The filter accepts a connection, and `agents` includes acts done through one.
- The picker and the CLI's `--actor` list connections with an act the reader can see, under the app's name.

## Acceptance

- Narrowed to a connection, the feed holds everything it changed, in order, and nothing its person did by hand
  (`blizzard:component-test-scoped`).
- A member granted only `winter` sees only its acts there, and a connection with none there is not in the picker
  (`blizzard:component-test-scoped`).
- `winter hub events --actor` accepts it (`fleet-cli:slice`), and the contract matches (`blizzard:openapi-drift`).
