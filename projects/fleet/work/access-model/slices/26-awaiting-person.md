---
name: awaiting-person
depends-on:
  - check-claims
code:
  - blizzard/src/blizzard/wire/chunk.py::ChunkSummary
  - blizzard/src/blizzard/hub/api/chunks.py::list_chunks
  - blizzard/src/blizzard/hub/api/chunk_views.py::ChunkViewAssembler
  - blizzard/web/projects/fleet/src/lib/chunk/chunk-card/chunk-blocked.ts::ChunkBlocked
---

# What waits for a person

Marks each chunk whose person has left, and lists them. It delivers "an admin can see what is waiting and why" of
`product:checked-at-start`, from `AwaitingPersonView` in [work.md](../spec/work.md) §Starting a step and the filter of
[surfaces.md](../spec/surfaces.md) §HTTP.

## Change

- An unfinished chunk whose person holds no membership carries `awaiting_person` beside its status. Detail names the
  person, and the summary never does.
- `GET /chunks?awaiting_person=true` lists those chunks, and both CLIs' chunk list takes the filter.
- The board card shows the marker as it shows `blocked`.

## Acceptance

- The marker appears when the membership ends, whether the check logs or enforces, carries when, and goes when the
  person is back; a finished chunk never has it. Verify with `blizzard:component-test-scoped`.
- The filter lists exactly the marked chunks the caller can see. Verify with `blizzard:component-test-scoped`.
- The card shows the marker and names nobody. Verify with `web:unit-test-scoped` and `web:story-render`.
- Both CLIs take the filter alike. Verify with `blizzard:cli-contract` and `fleet-cli:slice`.
