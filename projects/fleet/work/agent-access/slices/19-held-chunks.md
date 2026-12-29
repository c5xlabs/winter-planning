---
name: held-chunks
external: github:c5xlabs/winter-fleet#3145
depends-on:
  - run-as-chunks
code:
  - blizzard/src/winter_fleet/hub/domain/operations/restart.py::RestartService
  - blizzard/src/winter_fleet/hub/domain/operations/edit.py::EditService
  - blizzard/src/winter_fleet/hub/domain/operations/queue.py::GroupService
  - blizzard/src/winter_fleet/hub/domain/execution/decisions.py::DecisionService
  - blizzard/src/winter_fleet/hub/domain/execution/decisions.py::RequeueService
  - blizzard/src/winter_fleet/hub/domain/execution/questions.py::QuestionService
---

# Hold changes to a promoted chunk to its reach

Refuses a change that steers a promoted chunk's agents to anyone who does not cover what the chunk runs with. Delivers
`product:edits-held-to-reach` for chunks, resting on `assume:answers-held`. Spec
[Changing work that holds access](../spec.md#changing-work-that-holds-access).

## Change

- Adds `acts(graph)`: whether a node that acts on the hub is in a graph, or in one its edges lead to.
- For a promoted chunk that is not a builder, and whose graph, or the one the act sends it to, acts on the hub, each act
  under `chunk`, `decision`, and `question` in the spec's `HELD` set needs `covers`. Otherwise it answers
  `403 outranked-by-work`, with the verb and the area.
- The grant is read as it stands at that moment. While the person the chunk answers to is no member, all of these are
  refused.
- A runner's requeue keeps its effect, but the hub drops its note and writes a `note-refused` event when the person it
  names is not covered, or it names none.
- Pausing, resuming, stopping, completing, and requeueing without a note take the gate's verb alone, as today.

## Acceptance

- `acts` follows edges through several graphs and ends on a cycle (`blizzard:unit-test-scoped`).
- On an admin's promoted chunk that acts on the hub, a contributor may pause, and is refused a restart, a graph change,
  a grouping into it, a requeue with a note, a decision's note, and an answer (`blizzard:component-test-scoped`).
- The same acts pass for the contributor on a builder, on a chunk not promoted, and on a graph that never acts on the
  hub (`blizzard:component-test-scoped`).
- A runner's requeue with a contributor's note requeues the chunk, stores no note, and writes the event; one from a
  covered person keeps the note (`blizzard:component-test-scoped`).

## Out of scope

- Cadences, routines, scopes, graphs, configuration files, and handovers: `held-cadences`, `held-graphs`, and
  `held-bulk-changes`.
