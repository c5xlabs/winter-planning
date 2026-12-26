---
name: project-reorder
external: github:c5xlabs/winter-fleet#3070
depends-on:
  - narrowed-chunk-views
code:
  - blizzard/src/winter_fleet/hub/domain/operations/queue.py::QueueService
  - blizzard/src/winter_fleet/hub/api/queue.py::replace_queue
  - blizzard/src/winter_fleet/hub/api/queue.py::place_in_queue
  - blizzard/src/winter_fleet/hub/api/queue.py::place_in_backlog
---

# Reordering within one's projects

Lets someone who holds `queue:reorder` in some projects arrange those chunks among the places they already hold. It
delivers `product:reorder-within-project` by [visibility.md](../spec/visibility.md) §Reordering within a project. It
covers promoting and demoting too (`decision:access-model/top-of-list`).

## Change

- `reorder` and `place` take the projects the actor may reorder and move only those chunks. Held tenant-wide, they act
  as today.
- A reorder answers with the caller's own view of the list, numbered as they see it.
- Promoting and demoting place a chunk, at the top or after another, among the places held by projects whose work the
  actor controls. An anchor they see and do not control answers 403, and a hidden one `not_in_list`.
- A named or anchoring chunk the actor sees and may not reorder answers 403 naming `queue:reorder` and its project. One
  they cannot see answers `not_in_list`.

## Acceptance

- Moving a `winter` chunk to the top gives it the first place a `winter` chunk held and moves no other project's chunk,
  with tied positions and at both ends of the list. Verify with `blizzard:unit-test-scoped`.
- Through the queue and backlog routes, the two refusals answer as above, the answer to a reorder holds no other
  project's chunk, and a tenant-wide holder's result is as before. Verify with `blizzard:component-test-scoped`.
- Someone who controls work in `winter` alone promotes a chunk to the top, and it stands first among `winter`'s and
  passes no `blizzard` chunk; after a `blizzard` chunk they see, it is refused. Demoting does the same in the backlog,
  and an admin's placement is as before. Verify with `blizzard:component-test-scoped`.
- Two actors reordering different projects at once lose neither change. Verify with `blizzard:postgres-uow-concurrency`.
