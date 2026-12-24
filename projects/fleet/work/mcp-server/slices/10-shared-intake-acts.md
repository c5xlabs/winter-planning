---
name: shared-intake-acts
depends-on:
  - epic:access-model
code:
  - blizzard/src/winter_fleet/hub/api/chunks.py::ingest_chunk
  - blizzard/src/winter_fleet/hub/api/work_sources.py::create_work_item
  - blizzard/src/winter_fleet/hub/api/questions.py::answer_question
  - blizzard/src/winter_fleet/hub/api/queue.py::place_in_queue
  - blizzard/src/winter_fleet/hub/api/queue.py::place_in_backlog
  - blizzard/src/winter_fleet/wire/queue.py::PlacementRequest
---

# One function per act on intake, questions, and order

Does the same for the remaining acts a tool needs, and adds the one placement none of today's forms gives: last in the
list (`run` and `place_chunk` in [Tools](../spec.md#tools)). Prepares `product:work-tools`.

## Change

- Ingesting, creating a hub work item, answering a question, and placing a chunk in the queue or the backlog each have
  one function that the board's route calls.
- `PlacementRequest` gains the form `back`, which lands the chunk last among those the caller may reorder, read under
  the list's lock. The other forms are unchanged.

## Acceptance

- The existing route tests of these acts pass unchanged (`blizzard:component-test-scoped`).
- `back` lands last after a concurrent placement, and for someone who may reorder only `winter` takes the last place a
  `winter` chunk held (`blizzard:component-test-scoped`).
- The gained request form is additive (`blizzard:openapi-drift`, `blizzard:compat`), and both clients generated from the
  contract build (`web:client-drift`, `fleet-cli:bootstrap`).
