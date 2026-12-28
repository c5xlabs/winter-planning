---
name: step-tokens
external: github:c5xlabs/winter-fleet#3127
depends-on:
  - step-grants
code:
  - blizzard/src/winter_fleet/hub/store/internal/hub_scoped_reads.py::HubScopedReads
---

# Issue a token for one step

Adds the two routes a runner calls to get and renew a step's token. Delivers `product:scoped-credential` and
`engineering:runner-token-unchanged`: the runner proves it holds the chunk with the credential and route token it
already has. Spec [Runner and hub](../spec.md#runner-and-hub) and [Data](../spec.md#data).

## Change

- `POST /api/fleet/chunks/{chunk_id}/hub-access` answers a `wfw_` token, its tenant, the hub's URL, and its expiry.
  `POST …/renewals` extends it.
- Adds `step_tokens`, which stores the token's hash only, in the form a sentinel's token has, shared with it if that has
  landed. A second request for the same grant ends the earlier token.
- Answers `404 no-hub-access`, `409 person-left`, and `409 route-lost` as the spec gives them, and the flag's own `404`
  while `agent-access` is off.
- The mock hub serves both routes with each answer selectable (`bzh:wire-change-extends-mock`).
- No hub route accepts the token yet, and no runner asks for one.

## Acceptance

- The holder of the route gets a token with 15 minutes of life; another runner, a stale route token, and an ended visit
  are refused, each with its own answer (`blizzard:component-test-scoped`).
- A renewal after a lapse succeeds while the visit is open and the route stands, and is refused after either ends
  (`blizzard:component-test-scoped`).
- The database, the logs, and the OpenAPI examples never hold the token itself (`blizzard:component-test-scoped`).
- With the flag off both routes answer `404` naming it, and the runner's own credential is accepted on exactly the
  routes it was before (`blizzard:component-test-scoped`).
- The contract documents are regenerated and the mock matches them (`blizzard:openapi-drift`, `blizzard:contract-drift`,
  `blizzard:compat`, `blizzard-mock:unit-test-scoped`).
- The migration and the store's contract file pass (`blizzard:postgres-migration-fixtures`, `blizzard:store-contract`).
