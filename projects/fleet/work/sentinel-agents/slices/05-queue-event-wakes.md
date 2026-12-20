---
name: queue-event-wakes
depends-on:
  - define-sentinels
code:
  - blizzard/src/blizzard/hub/store/internal/garden_proposal_store.py::GardenProposalStore.create
  - blizzard/src/blizzard/hub/store/internal/garden_proposal_store.py::GardenProposalStore.insert_delivered
  - blizzard/src/blizzard/hub/store/internal/chunk_rows.py::insert_chunk_rows
  - blizzard/src/blizzard/hub/store/internal/chunk_queue_store.py::ChunkQueueStore.record_demote_with_position
  - blizzard/src/blizzard/hub/store/internal/chunk_escalations_store.py::ChunkEscalationsStore.record_escalation
  - blizzard/src/blizzard/hub/store/internal/chunk_escalations_store.py::ChunkEscalationsStore.record_bounce_escalation
  - blizzard/src/blizzard/hub/store/internal/chunk_questions_store.py::ChunkQuestionsStore.record_question
  - blizzard/src/blizzard/hub/store/internal/chunk_decisions_store.py::ChunkDecisionsStore.record_decision
  - blizzard/src/blizzard/hub/store/internal/chunk_hub_exec_store.py::ChunkHubExecStore.record_hub_step_transition
  - blizzard/src/blizzard/hub/store/internal/chunk_movement_store.py::ChunkMovementStore.record_transition
  - blizzard/src/blizzard/hub/store/internal/chunk_lifecycle_store.py::ChunkLifecycleStore.record_completion
---

# Queue a wake with its cause

Writes a wake for each sentinel an event concerns, in the transaction that writes the event. Delivers
`engineering:wake-recorded`, the queueing half of `engineering:wake-queue`, and the event table of
`product:wake-react-stop`. Spec [wakes.md](../spec/wakes.md#queueing-a-wake); whose events count is
`assume:wakes-within-reach`. Behind the flag: no wake is written while it is off.

## Change

- Adds `sentinel_wakes`, `Cause`, and `IWriteWakeRepository.queue`, one insert-select that answers how many it wrote.
- Each of the six events calls it in its own unit, naming the step that caused it when there is one.
- A wake joins the seat its sentinel's lifetime scope names. A paused sentinel's wakes queue too.

## Acceptance

- Each event in the spec's table queues one wake for a sentinel declared for it and none for one that is not, with its
  subject and causing step (`blizzard:component-test-scoped`).
- A unit that rolls back leaves no wake, and a fact replayed without writing a row queues none
  (`blizzard:component-test-scoped`).
- A chunk created and promoted in one unit queues no `chunk.awaiting-promotion`; a demoted one does
  (`blizzard:component-test-scoped`).
- `chunk.delivered` is queued once per chunk on each of its three paths, and never for a chunk that landed nothing
  (`blizzard:component-test-scoped`).
- An event in `blizzard` wakes no sentinel whose identity reaches only `winter` (`blizzard:component-test-scoped`).
- A crash at any point in these units leaves the event and its wakes both written or both absent
  (`blizzard:crash-sweep-ci`).
