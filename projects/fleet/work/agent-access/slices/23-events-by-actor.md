---
name: events-by-actor
depends-on:
  - agent-principal
code:
  - blizzard/src/blizzard/hub/api/events.py::list_events
  - blizzard/src/blizzard/hub/api/events.py::_event_view
  - blizzard/src/blizzard/wire/events.py::EventView
  - blizzard/src/blizzard/hub/cli/events.py::events
  - blizzard/projects/hub-cli/src/diagnostics.rs::feed
---

# Filter events to what agents did

Reads `acts` through the events feed, narrowed to agents or one identity, from the API and both CLIs. Delivers
`product:attributed-acts` short of the board. The filter is complete without an agent-operator, so it is not behind the
flag (`decision:agent-access/one-flag`). Spec [What agents did](../spec.md#what-agents-did).

## Change

- `GET /api/events` takes `actor=agents` or `actor=identity:…`, and answers acts as rows of kind `act` with an
  `ActView`, newest first. The other filters and the cursor apply.
- `GET /api/events/actors` lists the actors with an act the caller can see.
- `winter hub events` takes `--actor`.
- An actor's kind is looked up in one table, which a later epic adds its own to.
- Without `actor` the feed is unchanged.

## Acceptance

- `agents` answers agents' acts and nothing a person did by hand; `identity:` answers everything that identity changed,
  in order, across pages, and combines with the time range (`blizzard:component-test-scoped`).
- A member granted only `winter` sees only acts in `winter`, in the feed and among the actors
  (`blizzard:component-test-scoped`).
- An unknown kind of actor is refused, naming the kinds there are (`blizzard:component-test-scoped`).
- `--actor` answers the same rows from both CLIs, each showing the agent, the identity, the work, and the person
  (`blizzard:component-test-scoped`, `fleet-cli:slice`).
- The contract documents are regenerated and additive (`blizzard:openapi-drift`, `blizzard:cli-contract`,
  `web:client-drift`, `blizzard:compat`).

## Out of scope

- `key:`: `key-boundary`. `connection:` and `sentinel:`: their own epics.
