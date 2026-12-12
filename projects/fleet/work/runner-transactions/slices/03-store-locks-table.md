---
name: store-locks-table
code:
  - blizzard/src/blizzard/runner/store/schema.py::metadata
external: github:paul-gross/blizzard#2742
---

# Store locks table

Adds the host-scoped `store_locks` table and the key-lock acquisition over it, with nothing declaring a key yet.
Delivers the lock-row half of `engineering:declared-locks` and `product:no-visible-change`'s store promise; shaped by
`decision:runner-transactions/lock-rows`. Spec [locks.md](../spec/locks.md#data) and
[locks.md](../spec/locks.md#how-each-lock-is-taken).

## Change

- A runner store revision creates `store_locks (namespace, key)`, expansion only (`bzh:store-expand-contract`); the
  schema marks it host-scoped and never transferred, and `contracts/store/runner.json` gains it.
- Extend the runner head at landing, keeping one chain. Add the colocated migration test using the repository's current
  fixtures, including both backends when available.
- `runner/store/internal/host_lock_store.py` adds `lock_keys(conn, keys)`: for each key in rank order, create its row
  under a savepoint when absent, swallowing a concurrent creator's `IntegrityError`, then lock it with a no-op `UPDATE`.
- `runner/transactions.py` adds `RunnerLock`, `RunnerLockKey`, and its four builders.

## Acceptance

- A populated parent upgrades with its facts intact and an empty `store_locks`; downgrading removes only the new table
  (`blizzard:unit-test` on the colocated revision test).
- The store contract and baseline pass with the new revision, and the exported contracts match
  (`blizzard:store-contract`, `blizzard:store-baseline`, `blizzard:contract-drift`); the runner chain migrates on
  throwaway Postgres (`blizzard:manual-postgres-runner-migrations`).
- A runner host seeded by the last released build migrates onto this build, runs, and reports no invariant breach
  (`blizzard:rehearsal`).
- `lock_keys` called for one key in two units, one after the other, leaves one row, and keys sort by namespace rank,
  then key (`blizzard:component-test`).
