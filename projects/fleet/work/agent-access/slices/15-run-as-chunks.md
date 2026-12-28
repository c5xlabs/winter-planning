---
name: run-as-chunks
external: github:c5xlabs/winter-fleet#3128
depends-on:
  - acts-on-hub-nodes
  - run-as-record
code:
  - blizzard/src/winter_fleet/hub/api/chunks.py::ingest_chunk
  - blizzard/src/winter_fleet/hub/api/chunks.py::patch_chunk
  - blizzard/src/winter_fleet/hub/api/chunks.py::promote_chunk
  - blizzard/src/winter_fleet/hub/api/work_sources.py::create_work_item
  - blizzard/src/winter_fleet/hub/api/routines.py::run_routine
  - blizzard/src/winter_fleet/hub/domain/chunk/ingest.py::IngestService
  - blizzard/src/winter_fleet/hub/domain/operations/edit.py::EditService
  - blizzard/src/winter_fleet/wire/chunk.py::ChunkDetail
---

# Choose what a chunk runs as

Lets whoever queues a chunk set its run-as, and shows it. Delivers the hub's part of `product:run-as-chosen` for chunks,
and the refusals of `product:bounded-by-queuer`, shaped by `decision:agent-access/queuer-leaves`. Spec
[Choosing and showing](../spec.md#choosing-and-showing) and [Domain](../spec.md#domain).

## Change

- Ingest, work item creation, a routine run, and a chunk's edit accept `run_as`, default builder. A choice its caller
  does not cover is refused with `403 may-not-run-as`, naming the first verb missing and its area.
- The choice is judged again when something that is not a session ingests or promotes a chunk, against the person it
  would then answer to.
- `GET /run-as-choices` answers what the caller may choose in a project.
- `ChunkDetail` carries `run_as` and `run_as_editable`.
- While `agent-access` is off, the field is ignored, the view shows a builder, and the choices route answers the flag's
  `404`.

## Acceptance

- Work queued with no choice is a builder. A contributor is refused an identity holding `admin` anywhere, and the
  refusal names the verb (`blizzard:component-test-scoped`).
- The choices hold the identities the caller may use and none they may not; a caller who may use none sees builder and
  themselves (`blizzard:component-test-scoped`).
- A chunk a contributor queues on their own behalf, once an admin promotes it, answers to and takes the reach of the
  admin (`blizzard:component-test-scoped`).
- An agent running as an identity is refused when it queues or promotes work on its person's whole behalf, and what it
  may queue shows the same person (`blizzard:component-test-scoped`).
- The contract documents and web client are regenerated, and the change is additive (`blizzard:openapi-drift`,
  `web:client-drift`, `blizzard:compat`).
