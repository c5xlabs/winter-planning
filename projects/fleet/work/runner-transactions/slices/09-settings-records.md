---
name: settings-records
depends-on:
  - runner-unit-of-work
code:
  - blizzard/src/blizzard/runner/store/internal/settings_store.py::RunnerSettingsStore
  - blizzard/src/blizzard/runner/store/internal/host_settings_store.py::HostSettingsStore
  - blizzard/src/blizzard/runner/store/internal/host_settings_record.py::HostSettingsRecord.lock
  - blizzard/src/blizzard/runner/store/internal/host_record_store.py::HostWorkspaceStore
  - blizzard/src/blizzard/runner/settings/authoring.py::RunnerSettingsAuthoring
  - blizzard/src/blizzard/runner/host_records/service.py::HostRecordService
external: github:paul-gross/blizzard#2748
---

# Settings records

Moves each standalone settings and host record write onto a unit its caller opens with a declared key. Delivers
`engineering:declared-locks` and `engineering:decisions-covered` for runner settings, host settings, and host records.
Spec [handles.md](../spec/handles.md#standalone-locked-writes) and
[locks.md](../spec/locks.md#decisions-and-their-cover).

## Change

- `write` and `seed` on the runner and host settings stores, and `apply` on the host record stores, take a required
  `LockedRunnerTransaction` and check coverage of their key.
- Each standalone caller in the spec's table opens the unit and declares the key. Stopped-host record writes use the
  ordinary host opener after the store check; only transfer and removal use offline units. Include
  `HostSettingsSeeder.seed` and preserve `SettingsWrites` validation, seed and history behavior.
- A runner settings write keeps refusing a runner with no identity row, by a read under the lock; a host settings write
  inserts its row at revision 0 when absent, under the lock; a host record create reads existence under the lock and
  refuses `RecordExists`.
- Until `settings-apply` lands, the apply keeps its handle, and its `lock_locked` takes the same keys through
  `lock_keys` on the handle's connection before its row locks ([locks.md](../spec/locks.md#decisions-and-their-cover),
  settings apply row).

## Acceptance

- Every settings and record write given a unit not covering its key raises `TransactionMisuse`, and its `transaction`
  parameter has no default (`blizzard:unit-test`).
- A host record create of a key already present is refused `RecordExists`, as today: a behavior pin; the race is driven
  on Postgres by `postgres-proof` (`blizzard:component-test`).
- The apply's refused document and dry run pass unchanged (`blizzard:component-test`).
- The full crash sweep passes, and the crash-point id guard passes unchanged (`blizzard:crash-sweep`,
  `blizzard:unit-test`).

## Out of scope

- The apply's own unit, in `settings-apply`.
