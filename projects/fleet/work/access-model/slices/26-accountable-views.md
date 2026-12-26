---
name: accountable-views
external: github:c5xlabs/winter-fleet#3077
depends-on:
  - accountable-record
code:
  - blizzard/src/winter_fleet/hub/api/chunk_detail.py::ChunkDetailLoader
  - blizzard/src/winter_fleet/wire/chunk.py::ChunkDetail
  - blizzard/src/winter_fleet/wire/cadence.py::CadenceView
  - blizzard/src/winter_fleet/hub/api/cadences.py::get_cadence
---

# Detail shows the person

Shows whom a chunk or a cadence answers to where it is read in detail. It delivers the API half of
`product:accountable-user` from the views of [surfaces.md](../spec/surfaces.md) §HTTP.

## Change

- A chunk's detail gains its person and the history of who had it. A cadence's detail gains its person; its list does
  not.
- No summary and no live update carries either.

## Acceptance

- A chunk ingested by a contributor and promoted by an admin shows the admin, and its history shows both with their
  causes; one a cadence minted shows the cadence's person. Verify with `blizzard:component-test-scoped`.
- A census of the chunk summary, the cadence list, and the live payloads fails one that gains a person. Verify with
  `blizzard:unit-test-scoped`.
- A client of this release reads a chunk from a hub of the release before. Verify with `blizzard:component-test-scoped`.
- The schema, the web client, the clients' bound contract, and the change note are current, and the additions are no
  break. Verify with `blizzard:openapi-drift`, `web:client-drift`, `fleet-cli:slice`, `blizzard:compat`, and
  `blizzard:change-notes`.
