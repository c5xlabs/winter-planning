---
name: narrowed-chunk-views
external: github:c5xlabs/winter-fleet#3068
depends-on:
  - narrowed-reads
code:
  - blizzard/src/winter_fleet/hub/api/queue.py::QueueViewAssembler
  - blizzard/src/winter_fleet/hub/api/chunk_views.py::blocked_view
  - blizzard/src/winter_fleet/hub/api/chunk_views.py::ChunkViewAssembler
  - blizzard/src/winter_fleet/hub/api/flows.py::get_flow
  - blizzard/src/winter_fleet/wire/chunk.py::ChunkDetail
---

# Queue, line, and waits without the hidden ones

Closes the ways a chunk's own views would tell of work the caller cannot see. It delivers `product:no-project-leaks` and
the numbering of `product:reorder-within-project` from the chunk rows of [visibility.md](../spec/visibility.md)
§Surfaces.

## Change

- The queue, the backlog, and the line waiting to land number what the caller sees from one. The queue's cursor is a
  visible chunk's id. The line is judged over every submission and then filtered, and a turn, verdict, landing, or
  record entry of a hidden chunk is omitted.
- A wait on a hidden chunk shows only as `blocked_elsewhere`, and a chunk's neighbourhood holds visible chunks only.
- A chunk names its runner, workspace, environments, and host only to a caller with the tenant-wide view, in its
  summary, detail, questions, decisions, usage, and requeue notes alike. `delete_refusal` and a work item's link name no
  hidden chunk.
- A caller with the tenant-wide view gets today's answers, with `blocked_elsewhere` false.
- The census no longer lists these routes as owed.

## Acceptance

- A member of `winter` sees its queue, backlog, and flows numbered from one, pages them to the end, and finds no gap or
  count that tells of others. Verify with `blizzard:component-test-scoped`.
- A `winter` chunk waiting on a `blizzard` one answers `blocked_elsewhere` with no id, name, or count of it. Verify with
  `blizzard:component-test-scoped`.
- A `winter` submission behind a `blizzard` one is never shown as next. Verify with `blizzard:component-test-scoped`.
- No chunk view, question, or decision gives that member a runner, workspace, environment, or host. Verify with
  `blizzard:component-test-scoped`.
- The schema, the web client, and the change note are current, and the additions are no break. Verify with
  `blizzard:openapi-drift`, `web:client-drift`, `blizzard:compat`, and `blizzard:change-notes`.
- A client of this release reads a chunk from a hub of the release before. Verify with `blizzard:component-test-scoped`.
- The clients' bound contract is current. Verify with `fleet-cli:slice`.
