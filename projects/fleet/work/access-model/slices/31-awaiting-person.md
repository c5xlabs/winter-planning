---
name: awaiting-person
external: github:c5xlabs/winter-fleet#3119
depends-on:
  - check-claims
  - narrowed-chunk-views
code:
  - blizzard/src/winter_fleet/wire/chunk.py::ChunkSummary
  - blizzard/src/winter_fleet/hub/api/chunks.py::list_chunks
  - blizzard/src/winter_fleet/hub/api/chunk_views.py::ChunkViewAssembler
  - blizzard/web/projects/fleet/src/lib/chunk/chunk-card/chunk-blocked.ts::ChunkBlocked
---

# What waits for a person

Marks each chunk and cadence whose person has left, and lists the chunks. It delivers "an admin can see what is waiting
and why" of `product:checked-at-start`, from `AwaitingPersonView` in [work.md](../spec/work.md) §Starting a step and the
filter of [surfaces.md](../spec/surfaces.md) §HTTP.

## Change

- An unfinished chunk whose person holds no membership carries `awaiting_person` beside its status, and so does an
  enabled cadence. Detail names the person, and the summary and the cadence list never do.
- `GET /chunks?awaiting_person=true` lists those chunks.
- The board card shows the marker as it shows `blocked`, and the cadence list shows its own.

## Acceptance

- The marker appears when the membership ends, whether the check logs or enforces, carries when, and goes when the
  person is back; a finished chunk never has it. Verify with `blizzard:component-test-scoped`.
- With sign-in off nothing carries the marker. Work that still answers to `operator` once sign-in is on carries it with
  no date. Verify with `blizzard:component-test-scoped`.
- The filter lists exactly the marked chunks the caller can see. Verify with `blizzard:component-test-scoped`.
- The card shows the marker and names nobody. Verify with `web:unit-test-scoped` and `web:story-render`.
- The schema, the web client, and the change note are current. Verify with `blizzard:openapi-drift`, `web:client-drift`,
  and `blizzard:change-notes`.
- A client of this release reads a chunk from a hub of the release before. Verify with `blizzard:component-test-scoped`.
- The addition is no break, and the clients' bound contract is current. Verify with `blizzard:compat` and
  `fleet-cli:slice`.
