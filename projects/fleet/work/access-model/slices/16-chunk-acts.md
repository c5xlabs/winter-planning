---
name: chunk-acts
external: github:c5xlabs/winter-fleet#3018
depends-on:
  - one-gate
  - actors-by-id
code:
  - blizzard/src/winter_fleet/hub/domain/operations/restart.py::RestartService
  - blizzard/src/winter_fleet/hub/domain/operations/stop.py::StopService
  - blizzard/src/winter_fleet/hub/domain/execution/decisions.py::RequeueService
  - blizzard/src/winter_fleet/hub/domain/operations/pause.py::PauseService
  - blizzard/src/winter_fleet/hub/domain/operations/promote.py::PromoteService
  - blizzard/src/winter_fleet/hub/domain/execution/questions.py::QuestionService
---

# Who did what to a chunk

Records each person's act on a chunk in the transaction that makes it, and lists them. It delivers
`product:acts-by-person` on the hub and builds `Act` and its repository, from [work.md](../spec/work.md) §Acts,
[store.md](../spec/store.md) §Tables, and [surfaces.md](../spec/surfaces.md) §HTTP.

## Change

- A revision adds `acts`. `IWriteActRepository` records an act inside the caller's transaction, from the `Principal`.
- The services behind every mutating chunk route, questions, decisions, dependencies, and queue order included, take the
  `Principal` and record one act. A request that changes nothing records none, so a repeated pause or resume no longer
  writes a fact either.
- A runner's own pause or resume, which names nobody yet, records the runner and no person.
- `GET /chunks/{id}/acts` answers a chunk's acts, newest first, in pages. It names each person by their current username
  through `hub/api/usernames.py`, as the other views do.

## Acceptance

- Each of those routes writes one act naming its verb, project, subject, person, and `via`; a repeated pause, a runner's
  included, writes none, and a failed change rolls its act back. Verify with `blizzard:component-test-scoped`.
- The acts route shows who paused a chunk and who resumed it, by current name, and answers 404 for a chunk the caller
  cannot see. Verify with `blizzard:component-test-scoped`.
- A crash between a change and its act leaves neither. Verify with `blizzard:crash-sweep-ci`.
- The store and HTTP contracts, the web client, and the change note are current. Verify with `blizzard:store-contract`,
  `blizzard:openapi-drift`, `web:client-drift`, and `blizzard:change-notes`.
