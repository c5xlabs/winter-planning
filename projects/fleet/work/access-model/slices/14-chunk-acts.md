---
name: chunk-acts
depends-on:
  - one-gate
code:
  - blizzard/src/blizzard/hub/domain/operations/restart.py::RestartService
  - blizzard/src/blizzard/hub/domain/operations/stop.py::StopService
  - blizzard/src/blizzard/hub/domain/execution/decisions.py::RequeueService
  - blizzard/src/blizzard/hub/domain/operations/pause.py::PauseService
  - blizzard/src/blizzard/hub/domain/operations/promote.py::PromoteService
  - blizzard/src/blizzard/hub/domain/execution/questions.py::QuestionService
---

# Who did what to a chunk

Records each person's act on a chunk in the transaction that makes it, and lists them. It delivers
`product:acts-by-person` on the hub and builds `Act` and its repository, from [work.md](../spec/work.md) §Acts,
[store.md](../spec/store.md) §Tables, and [surfaces.md](../spec/surfaces.md) §HTTP.

## Change

- A revision adds `acts`. `IWriteActRepository` records an act inside the caller's transaction, from the `Principal`.
- The services behind every mutating chunk route, questions, decisions, dependencies, and queue order included, take the
  `Principal` and record one act. A request that changes nothing records none.
- `GET /chunks/{id}/acts` answers a chunk's acts, newest first, in pages.

## Acceptance

- Each of those routes writes one act naming its verb, project, subject, person, and `via`; a repeated pause writes
  none, and a failed change rolls its act back. Verify with `blizzard:component-test-scoped`.
- The acts route shows who paused a chunk and who resumed it, by current name, and answers 404 for a chunk the caller
  cannot see. Verify with `blizzard:component-test-scoped`.
- A crash between a change and its act leaves neither. Verify with `blizzard:crash-sweep-ci`.
- The store and HTTP contracts are current. Verify with `blizzard:store-contract` and `blizzard:openapi-drift`.
