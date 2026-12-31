---
name: queue-other-events
external: github:c5xlabs/winter-fleet#3190
depends-on:
  - define-sentinels
code:
  - blizzard/src/winter_fleet/hub/store/internal/chunk_rows.py::insert_chunk_rows
  - blizzard/src/winter_fleet/hub/store/internal/chunk_queue_store.py::ChunkQueueStore.record_demote_with_position
  - blizzard/src/winter_fleet/hub/store/internal/chunk_escalations_store.py::ChunkEscalationsStore.record_escalation
  - blizzard/src/winter_fleet/hub/store/internal/chunk_escalations_store.py::ChunkEscalationsStore.record_bounce_escalation
  - blizzard/src/winter_fleet/hub/store/internal/chunk_questions_store.py::ChunkQuestionsStore.record_question
  - blizzard/src/winter_fleet/hub/store/internal/chunk_decisions_store.py::ChunkDecisionsStore.record_decision
  - blizzard/src/winter_fleet/hub/store/internal/chunk_hub_exec_store.py::ChunkHubExecStore.record_hub_step_transition
  - blizzard/src/winter_fleet/hub/store/internal/chunk_movement_store.py::ChunkMovementStore.record_transition
  - blizzard/src/winter_fleet/hub/store/internal/chunk_lifecycle_store.py::ChunkLifecycleStore.record_completion
---

# Queue a wake for every event

Writes a wake for the five events left after proposals, each in the transaction that writes the event, and lets a
definition name them. Delivers the rest of `engineering:wake-recorded` and the event table of `product:wake-react-stop`.
Spec [wakes.md](../spec/wakes.md#queueing-a-wake); whose events count is `assume:wakes-within-reach`. Behind the flag.

## Change

- Each of the five calls `IWriteWakeRepository.queue` in its own unit, naming the step that caused it when there is one.
- A definition that lists one of them is no longer refused.

## Acceptance

- Each event in the spec's table queues one wake for a sentinel declared for it and none for one that is not, with its
  subject and causing step (`blizzard:component-test-scoped`).
- A unit that rolls back leaves no wake, and a fact replayed without writing a row queues none
  (`blizzard:component-test-scoped`).
- A chunk created and promoted in one unit queues no `chunk.awaiting-promotion`; a demoted one does
  (`blizzard:component-test-scoped`).
- `chunk.delivered` is queued once per chunk on each of its three paths, and never for a chunk that landed nothing
  (`blizzard:component-test-scoped`).
- A crash at any point in these units leaves the event and its wakes both written or both absent
  (`blizzard:crash-sweep-ci`).
- With `question:answer` a sentinel answers the worker's question that woke it (`blizzard:component-test-scoped`).
