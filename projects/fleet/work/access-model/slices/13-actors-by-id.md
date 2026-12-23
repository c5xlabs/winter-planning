---
name: actors-by-id
external: github:c5xlabs/winter-fleet#2992
code:
  - blizzard/src/winter_fleet/hub/api/user_names.py::user_names
  - blizzard/src/winter_fleet/hub/domain/operations/pause.py::PauseService
  - blizzard/src/winter_fleet/hub/domain/operations/stop.py::StopService
  - blizzard/src/winter_fleet/hub/api/runners.py::pause_runner
  - blizzard/src/winter_fleet/wire/sse.py::ChunkChangedPayload
---

# Records name people by id

Writes a user id wherever a record names who acted. It delivers `engineering:actors-by-user-id` for the existing
columns, so an act survives a renamed sign-in (`product:acts-by-person`), from [work.md](../spec/work.md) §Acts and
[store.md](../spec/store.md) §Migration step 6.

## Change

- Every human route passes the caller's user id where it passed a username.
- A revision rewrites the usernames in the columns the migration lists to ids, and leaves the values it says to leave.
  Its downgrade writes usernames back in the same columns and touches no other.
- Whatever leaves the hub names the person: views, the activity feed, live updates, a refusal that says who acted first,
  and what a runner reads, a worker's prompt included. A field that shows a username today still does. A value that is
  no user's id shows as written.

## Acceptance

- After the upgrade, each listed column holds an id or a value the migration leaves; a second run changes nothing, and
  the downgrade restores the names, but where the migration keeps the id, and leaves every other column's ids alone.
  Verify with `blizzard:component-test-scoped` and `blizzard:postgres-migration-fixtures`.
- A row that holds `operator` stays the operator's in a hub where a user has that username, and one that a host and a
  user could both have written stays as it is. Verify with `blizzard:component-test-scoped`.
- Every view, refusal, activity row, and live update that names a person shows the same text before and after the
  upgrade, and so do the runner's own pages and the prompt a worker gets with an answer. Verify with
  `blizzard:component-test-scoped`.
- A person pauses a chunk, their stored username changes, and the chunk's views and the live update show the new one.
  Verify with `blizzard:component-test-scoped`.
- Upgrading, downgrading, and upgrading again keeps every act with its person, one whose username is `operator` or a
  host's name included, and so does a run stopped after any batch. Verify with `blizzard:component-test-scoped`.
- A structural check fails a human route that passes a username as an actor, but for the sign-in log. Verify with
  `blizzard:structural-gate`.
- The store contract is current. Verify with `blizzard:store-contract`.

## Out of scope

- A way to change one's username. The hub has none, so the test changes the stored user.
