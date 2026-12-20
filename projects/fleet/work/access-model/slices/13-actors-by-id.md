---
name: actors-by-id
code:
  - blizzard/src/blizzard/hub/api/user_names.py::user_names
  - blizzard/src/blizzard/hub/domain/operations/pause.py::PauseService
  - blizzard/src/blizzard/hub/domain/operations/stop.py::StopService
  - blizzard/src/blizzard/hub/api/runners.py::pause_runner
  - blizzard/src/blizzard/wire/sse.py::ChunkChangedPayload
---

# Records name people by id

Writes a user id wherever a record names who acted. It delivers `engineering:actors-by-user-id` for the existing
columns, so an act survives a renamed sign-in (`product:acts-by-person`), from [work.md](../spec/work.md) §Acts and
[store.md](../spec/store.md) §Migration step 6.

## Change

- Every human route passes the caller's user id where it passed a username.
- A revision rewrites stored usernames to ids, leaving ids and names that match no user as they are. Its downgrade
  writes usernames back.
- Views and live updates resolve an id to the person's current name. `operator`, `fold`, and `hub` show as written.

## Acceptance

- After the upgrade, every `*_by` column but `graph_nodes.judged_by` holds an id or one of the kept words; a second run
  changes nothing, and the downgrade restores the names. Verify with `blizzard:component-test-scoped` and
  `blizzard:postgres-migration-fixtures`.
- A person pauses a chunk, renames their sign-in, and the chunk's views and the live update show the new name. Verify
  with `blizzard:component-test-scoped`.
- A structural check fails a human route that passes a username as an actor. Verify with `blizzard:structural-gate`.
