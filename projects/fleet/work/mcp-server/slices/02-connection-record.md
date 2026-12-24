---
name: connection-record
depends-on:
  - epic:access-model
  - epic:access-keys
code:
  - blizzard/src/winter_fleet/hub/store/schema.py::GLOBAL_TABLES
  - blizzard/src/winter_fleet/hub/store/internal/hub_scoped_reads.py::HubScopedReads
  - blizzard/src/winter_fleet/foundation/platform_tracing/redaction.py::RedactingExporter
  - blizzard/src/winter_fleet/foundation/logging.py::LogFormat
---

# Connections and their tokens

Adds the connection, its tokens, and the caller a token resolves to, with nothing issuing one yet. Builds spec
[Domain](../spec.md#domain) and the `connections` and `connection_tokens` tables of [Data](../spec.md#data). Delivers
`engineering:connection-token-bound` and the reach half of `product:connection-reach`.

## Change

- One store revision adds both tables, each with its `reach` and its resolution across tenants by token hash.
- Access and refresh tokens are minted in an access key's form under their own prefixes
  (`decision:credential-prefixes`), and stored as hashes.
- A live access token resolves, on every call and with no cache, to a `Principal` whose reach is the approver's, met
  with the identity's when it has one.
- `last_used_at` is written at most once a minute and ends nothing.
- Both prefixes join the pattern `epic:access-keys` keeps in `foundation/`, which cleans spans and logs.

## Acceptance

- Reach follows `decision:access-model/both-allow`: narrowing the identity narrows the next resolution, and a verb the
  approver lacks is not gained when the identity gets it (`blizzard:unit-test-scoped`).
- A connection unused for six months still resolves. An unknown, expired, or ended token does not, nor does one whose
  approver has left the tenant (`blizzard:component-test-scoped`).
- The revision walks up and down on SQLite and Postgres (`blizzard:component-test-scoped`,
  `blizzard:postgres-migration-fixtures`), and the store contract matches (`blizzard:store-contract`).
- A token placed in a span attribute and in a log line leaves neither (`blizzard:unit-test-scoped`).
