---
name: events-by-actor
external: github:c5xlabs/winter-fleet#3153
depends-on:
  - agent-principal
code:
  - blizzard/src/winter_fleet/hub/api/events.py::list_events
  - blizzard/src/winter_fleet/hub/api/events.py::_event_view
  - blizzard/src/winter_fleet/wire/events.py::EventView
  - blizzard/projects/hub-cli/src/diagnostics.rs::feed
  - blizzard/tests/fleet-cli/inventory.py
---

# Filter events to what agents did

Reads `acts` through the events feed, narrowed to agents or one identity, from the API and `winter hub`. Delivers
`product:attributed-acts` short of the board. The filter is complete without an agent-operator, so it is not behind the
flag (`decision:agent-access/one-flag`). Spec [What agents did](../spec.md#what-agents-did).

## Change

- `GET /api/events` takes `actor=agents` or `actor=identity:…`, and answers acts as rows of kind `act` with an
  `ActView`, newest first. The other filters and the cursor apply.
- `GET /api/events/actors` lists the actors with an act the caller can see.
- `winter hub events` takes `--actor`, the native client's alone (`decision:new-client-commands`).
- An actor's kind is looked up in one table, which a later epic adds its own to.
- Without `actor` the feed is unchanged.

## Acceptance

- `agents` answers agents' acts and nothing a person did by hand; `identity:` answers everything that identity changed,
  in order, across pages, and combines with the time range (`blizzard:component-test-scoped`).
- A member granted only `winter` sees only acts in `winter`, in the feed and among the actors
  (`blizzard:component-test-scoped`).
- An unknown kind of actor is refused, naming the kinds there are (`blizzard:component-test-scoped`).
- `--actor` answers the same rows, each showing the agent, the identity, the work, and the person (`fleet-cli:slice`).
- The contract documents are regenerated and additive, and the Python client's is unchanged (`blizzard:openapi-drift`,
  `web:client-drift`, `blizzard:compat`, `blizzard:cli-contract`).

## Out of scope

- `key:`: `key-boundary`. `connection:` and `sentinel:`: their own epics.
