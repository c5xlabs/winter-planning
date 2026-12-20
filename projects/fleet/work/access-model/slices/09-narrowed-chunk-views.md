---
name: narrowed-chunk-views
depends-on:
  - narrowed-reads
code:
  - blizzard/src/blizzard/hub/api/queue.py::QueueViewAssembler
  - blizzard/src/blizzard/hub/api/chunk_views.py::blocked_view
  - blizzard/src/blizzard/hub/api/chunk_views.py::ChunkViewAssembler
  - blizzard/src/blizzard/hub/api/flows.py::get_flow
  - blizzard/src/blizzard/wire/chunk.py::ChunkDetail
---

# Queue, line, and waits without the hidden ones

Closes the ways a chunk's own views would tell of work the caller cannot see. It delivers `product:no-project-leaks` and
the numbering of `product:reorder-within-project` from the chunk rows of [visibility.md](../spec/visibility.md)
§Surfaces.

## Change

- The queue, the backlog, and the line waiting to land number what the caller sees from one. The queue's cursor is a
  visible chunk's id, and a turn held by a hidden chunk is omitted.
- A wait on a hidden chunk shows only as `blocked_elsewhere`, and a chunk's neighbourhood holds visible chunks only.
- A chunk names its runner, workspace, and host only to a caller with the tenant-wide view.
- A caller with the tenant-wide view gets today's answers, with `blocked_elsewhere` false.

## Acceptance

- A member of `winter` sees its queue, backlog, and flows numbered from one, pages them to the end, and finds no gap or
  count that tells of others. Verify with `blizzard:component-test-scoped`.
- A `winter` chunk waiting on a `blizzard` one answers `blocked_elsewhere` with no id, name, or count of it. Verify with
  `blizzard:component-test-scoped`.
- No chunk view gives that member a runner, workspace, or host. Verify with `blizzard:component-test-scoped`.
- The schema and web client are current, and the additions are no break. Verify with `blizzard:openapi-drift`,
  `web:client-drift`, and `blizzard:compat`.
