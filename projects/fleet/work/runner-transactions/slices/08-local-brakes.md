---
name: local-brakes
depends-on:
  - runner-unit-of-work
  - epoch-fence
code:
  - blizzard/src/blizzard/runner/store/internal/pause_store.py::PauseStore.locked_brakes
  - blizzard/src/blizzard/runner/store/internal/base.py::lock_identity_row
  - blizzard/src/blizzard/runner/throttle/pause.py::PauseService
external: github:paul-gross/blizzard#2747
---

# Local brakes

Moves the local pause, lift, and the ceiling's self-engagement onto a unit declaring the runner lock, and removes the
last `lock_identity_row` caller after takeover, recovery, asks and requeues have moved. Delivers
`engineering:one-write-entry` and `engineering:declared-locks` for the brake family. Spec
[handles.md](../spec/handles.md#members-folded-into-plain-methods) and
[locks.md](../spec/locks.md#decisions-and-their-cover).

## Change

- `PauseService.set_local_pause` and `.engage` open `begin()`, declare `runner_lock(runner_id)`, and call `local_brake`
  and `record_local_pause` with the unit; `record_local_pause` requires a `LockedRunnerTransaction`.
- `local_brake_locked`, `record_local_pause_locked`, `ILockedBrakes`, `_LockedBrakes`, `_conn_of`, `locked_brakes`, and
  `lock_identity_row` are removed, and the private `_write_locked` is renamed without the marker.

## Acceptance

- A pause and the ceiling's engagement for one runner on two threads each append one local pause fact, in turn, the
  second reading the first's (`blizzard:component-test`).
- `record_local_pause` given a unit that locked another runner raises `TransactionMisuse` (`blizzard:unit-test`).
- The full crash sweep passes, and the crash-point id guard passes unchanged (`blizzard:crash-sweep`,
  `blizzard:unit-test`).
