---
name: runner-acts-person
depends-on:
  - chunk-acts
code:
  - blizzard/src/blizzard/hub/api/fleet.py::pause_chunk
  - blizzard/src/blizzard/hub/api/fleet.py::resume_chunk
  - blizzard/src/blizzard/runner/api/chunk_detail.py::pause_chunk
  - blizzard/src/blizzard/foundation/fact_payloads.py::RequeueNoted
  - blizzard/src/blizzard/foundation/fact_payloads.py::PauseReported
  - blizzard/src/blizzard/runner/auth/session.py::RunnerSession
  - blizzard/src/blizzard/runner/api/control.py::patch_runner
  - blizzard/src/blizzard/runner/operator/requeue.py::RequeueService
---

# A runner's pages name who acted

Carries the signed-in person from a runner's own pages to the hub's record. It delivers the runner half of
`product:acts-by-person` and `engineering:actors-by-user-id` from [work.md](../spec/work.md) §Acts.

## Change

- The runner keeps the signed-in user's id in its session and sends it with a chunk's pause and resume, its requeue
  note, and its own pause. The client's `by` field is ignored.
- The hub judges the named person's `chunk:control` in the chunk's project now, answers 403 when they lack it, and
  records the act with the runner's id.
- Without an id, as from an older runner or with sign-in off, the act records the runner and no person.
- `blizzard-mock`'s hub accepts the same optional body and fact field.

## Acceptance

- A pause from a runner's page shows the person in the chunk's acts; with no id it shows the runner alone, and a guest's
  is refused. Verify with `blizzard:component-test-scoped`.
- A running hub and runner record the person through a real sign-in, for a pause, a resume, and a requeue. Verify with
  `blizzard:service-test-scoped`.
- The mock hub takes the pause with and without the body. Verify with `blizzard-mock:unit-test-scoped`.
- An older runner's calls still pass. Verify with `blizzard:compat`.
