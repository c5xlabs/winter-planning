---
name: transcript-segments
depends-on:
  - runner-unit-of-work
code:
  - blizzard/src/blizzard/runner/store/internal/lease_record_store.py::LeaseRecordStore.record_closure
  - blizzard/src/blizzard/runner/store/internal/lease_liveness_store.py::LeaseLivenessStore.record_spawn
  - blizzard/src/blizzard/runner/store/internal/lease_liveness_store.py::LeaseLivenessStore.record_identified_spawn
  - blizzard/src/blizzard/runner/store/internal/transcript_ledger_store.py::TranscriptLedgerStore
  - blizzard/src/blizzard/runner/lifecycle/attempt.py::Attempt
  - blizzard/src/blizzard/runner/lifecycle/dormant.py::DormantSession
  - blizzard/src/blizzard/runner/lifecycle/spawn.py::Spawner
external: github:paul-gross/blizzard#2752
---

# Transcript segments

Hands the lease adapters' transcript segment and park-resume writes to the domain, which composes them with the lease
write in one unit. Delivers the closure and spawn rows of `engineering:adapters-stay-apart`. Spec
[adapters.md](../spec/adapters.md#multi-concept-methods).

## Change

- `TranscriptLedgerStore.open_transcript_segment` takes over closing a lease's prior open segment and enqueuing its
  final row; `_open_transcript_segment` is removed.
- The closure's caller opens `begin()` and composes `record_closure` with `finalize_transcript_segment` for each open
  segment of the lease, read on the unit.
- The spawn's caller composes `record_spawn` with `open_transcript_segment`, and with `record_park_resume` when resuming
  a park; the identified spawn's caller composes `record_identified_spawn` with `open_transcript_segment`.

## Acceptance

- No lease adapter writes `transcript_segments`, `transcript_outbound_buffer`, or `park_resumes` (`blizzard:unit-test`).
- A closure or spawn that raises after its lease write leaves no segment change (`blizzard:component-test`).
- The full crash sweep passes, and the crash-point id guard passes unchanged (`blizzard:crash-sweep`,
  `blizzard:unit-test`).
- A runner host seeded by the last released build migrates onto this build, runs, and reports no invariant breach
  (`blizzard:rehearsal`).
