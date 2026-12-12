---
name: shared-unit-kernel
code:
  - blizzard/src/blizzard/hub/store/transactions.py::_Unit
  - blizzard/src/blizzard/hub/store/transactions.py::create_in_unit
  - blizzard/src/blizzard/hub/domain/kernel/transactions.py::TransactionMisuse
external: github:paul-gross/blizzard#2740
---

# Shared unit kernel

Lifts the hub's dialect-neutral unit mechanics into `foundation/store/` and moves the hub onto them, changing no lock,
statement, or error the hub's units take. Delivers `engineering:shared-unit-kernel`; shaped by
`decision:runner-transactions/shared-unit-kernel`. Spec [unit-of-work.md](../spec/unit-of-work.md#shared-kernel).

## Change

- `foundation/store/units.py` holds `TransactionMisuse`, `GraduationError`, `UnitState`, `accounted`, `graduate`, and
  `create_in_unit`; `hub/domain/kernel/transactions.py` re-exports the two errors.
- The hub's unit bookkeeping, `lock_set` guards, and statement listener call `accounted` and `graduate`; its lock
  vocabulary, tenant scope check, and tenant-open opener stay in the hub.
- No runner code changes.

## Acceptance

- `tests/component/hub/store/test_transactions.py` passes unchanged (`blizzard:component-test`).
- `test_hub_does_not_import_runner` and `test_runner_does_not_import_hub` pass (`blizzard:unit-test`).
- The hub's Postgres proof passes unchanged (`blizzard:postgres-uow-concurrency`).
