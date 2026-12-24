---
name: intake-and-answer-tools
depends-on:
  - mcp-endpoint
  - shared-intake-acts
---

# Tools that ingest, order, and answer

Adds `ingest_chunk`, `place_chunk`, and `answer_question` ([Tools](../spec.md#tools)), the rest of `product:work-tools`
and the ingest of `product:connection-acts`.

## Change

- `ingest_chunk` takes references to work, or a title and body for a hub work item, on the default graph. It always
  queues a builder and offers no `run_as`.
- `place_chunk` moves a chunk first, last, before, or after another, in whichever list holds it.
- `answer_question` answers a worker. The first answer wins, as it does on the board.

## Acceptance

- A chunk ingested through a connection shows `grok-bot`, the app, and the person it answers to
  (`blizzard:component-test-scoped`).
- A connection holding `chunk:ingest` and not `chunk:control` ingests a chunk and is refused its promotion
  (`blizzard:component-test-scoped`).
- An answer resumes the worker, and a second one is told who answered first (`blizzard:component-test-scoped`).
- `place_chunk` with `last` lands last, and cannot move a chunk outside the reach of `queue:reorder`
  (`blizzard:component-test-scoped`).
- The whole set offered to a connection as `admin` is the spec's table and nothing else, so none changes a graph, a
  cadence, or a member, creates a key, or approves a connection (`blizzard:unit-test-scoped`).
