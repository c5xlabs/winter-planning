---
name: reading-tools
depends-on:
  - mcp-endpoint
code:
  - blizzard/src/winter_fleet/hub/api/chunk_detail.py::ChunkDetailLoader
  - blizzard/src/winter_fleet/hub/api/queue.py::QueueViewAssembler
  - blizzard/src/winter_fleet/hub/api/questions.py::list_open_questions
---

# Tools that read the fleet

Adds `fleet_summary`, `get_chunk`, `list_queue`, and `list_questions` ([Tools](../spec.md#tools)), the seeing half of
`product:work-tools` (`decision:mcp-server/first-tools`).

## Change

- Each tool answers in the spec's shape from reads narrowed to the connection's reach.
- `fleet_summary` names what landed or stopped in its window and everything now stuck, whatever its age, each with its
  reason and since when.
- `fleet_summary` and `get_chunk` keep the newest entries of a list that does not fit and say how many more there are.
  The lists page by cursor.

## Acceptance

- From a seeded night, `fleet_summary` gives the chunks that landed, those that are stuck, and why; a chunk stuck for
  ten days is there, and one that landed ten days ago is not (`blizzard:component-test-scoped`).
- `get_chunk` on an escalated chunk gives its step, the escalation's reason, its open questions, and its last acts
  (`blizzard:component-test-scoped`).
- `list_queue` gives each list in order, with `winter`'s chunks numbered among themselves for a reach of `winter`
  (`blizzard:component-test-scoped`).
- No answer exceeds 32 KiB on a chunk with a long history, and each matches its output schema
  (`blizzard:component-test-scoped`).
