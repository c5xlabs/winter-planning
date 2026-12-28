---
name: run-as-record
external: github:c5xlabs/winter-fleet#3122
code:
  - blizzard/src/winter_fleet/hub/store/schema.py::chunks
  - blizzard/src/winter_fleet/hub/store/schema.py::cadences
  - blizzard/src/winter_fleet/hub/domain/chunk/model.py::Chunk
  - blizzard/src/winter_fleet/hub/domain/cadence/model.py::Cadence
---

# Record what work runs as

Adds `RunAs` to chunks and cadences, and the three rules every later slice asks: what work runs with, whether a person
covers that, and whether they may choose it. Serves `product:run-as-chosen` and `product:bounded-by-queuer`. Spec
[Domain](../spec.md#domain) and [Data](../spec.md#data). It builds on access-model's identities and accountable person
(`decision:epics-build-on-parts`).

## Change

- `chunks` and `cadences` hold `run_as`, default `builder`, and `run_as_identity_id`, set exactly when it is `identity`.
- `run_grant`, `covers`, and `choice_refusal` are pure functions over `access-model`'s `Principal` and `Reach`.
- A combined chunk keeps the survivor's value, and every way of creating a chunk writes `builder`.
- Removing an identity that a live chunk or a cadence runs as is refused with `access-model`'s `identity-in-use`, naming
  them.
- No route or command sets the value yet, so all work stays a builder.

## Acceptance

- A builder's grant is empty; a person's is their reach, with hub permissions only for a hub administrator; an
  identity's is its own grant in full, where its person lacks part of it too (`blizzard:unit-test-scoped`).
- `choice_refusal` refuses a contributor an identity holding `admin` anywhere, allows a tenant admin one holding `admin`
  across the tenant, and allows a person who is `admin` of `blizzard` and a guest elsewhere a `blizzard` admin identity
  but not a tenant-wide one. It names the first missing verb and its area (`blizzard:unit-test-scoped`).
- Existing chunks and cadences read `builder`, a row with a mismatched identity column is refused, grouping keeps the
  survivor's value, and an identity in use cannot be removed (`blizzard:component-test-scoped`).
- The migration and the store's contract file pass (`blizzard:postgres-migration-fixtures`, `blizzard:store-contract`).
