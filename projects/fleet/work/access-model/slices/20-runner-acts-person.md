---
name: runner-acts-person
external: github:c5xlabs/winter-fleet#3074
depends-on:
  - chunk-acts
code:
  - blizzard/src/winter_fleet/hub/api/fleet.py::pause_chunk
  - blizzard/src/winter_fleet/hub/api/fleet.py::resume_chunk
  - blizzard/src/winter_fleet/runner/api/chunk_detail.py::pause_chunk
  - blizzard/src/winter_fleet/foundation/fact_payloads.py::RequeueNoted
  - blizzard/src/winter_fleet/foundation/fact_payloads.py::PauseReported
  - blizzard/src/winter_fleet/runner/auth/session.py::RunnerSession
  - blizzard/src/winter_fleet/runner/api/control.py::patch_runner
  - blizzard/src/winter_fleet/runner/operator/requeue.py::RequeueService
---

# A runner's pages name who acted

Carries the signed-in person from a runner's own pages to the hub's record. It delivers the runner half of
`product:acts-by-person` and `engineering:actors-by-user-id` from [work.md](../spec/work.md) §Acts.

## Change

- The runner sends the signed-in user's id, which its session holds, with a chunk's pause and resume, its requeue note,
  and its own pause. A floor clear is not reported to the hub, so the runner keeps the id in its own store. For a
  signed-in person `by` is their username, whatever the client sent. A caller with no session, as
  `winter runner pause --by` is, keeps `by` as it sent it.
- For a pause or a resume of a chunk the hub judges the named person's `chunk:control` in the chunk's project now,
  answers 403 when they lack it, and records the act with the runner's id. The other three are never refused.
- Without an id, as from an older runner, with sign-in off, or in a session from before sessions held one, the act
  records the runner and no person.
- `blizzard-mock`'s hub accepts the same optional body and fact field.

## Acceptance

- A pause from a runner's page shows the person in the chunk's acts; with no id it shows the runner alone, and a guest's
  is refused. Verify with `blizzard:component-test-scoped`.
- A running hub and runner record the person through a real sign-in, for a pause, a resume, and a requeue. Verify with
  `blizzard:service-test-scoped`.
- The mock hub takes the pause with and without the body. Verify with `blizzard-mock:unit-test-scoped`.
- `--by` still names who paused when the runner's own CLI is used, and the runner's own pages show a username, never an
  id. Verify with `blizzard:component-test-scoped`.
- An older runner's calls still pass, and the change note says that a runner's page now refuses a pause or resume from a
  person the hub would refuse. Verify with `blizzard:compat` and `blizzard:change-notes`.
