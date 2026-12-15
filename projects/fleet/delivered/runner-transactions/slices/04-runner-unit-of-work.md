---
name: runner-unit-of-work
depends-on:
  - shared-unit-kernel
  - sqlite-writer-lock
  - store-locks-table
external: github:paul-gross/blizzard#2743
---

# Runner unit of work

Builds the runner's openers, tokens, and token resolution on the shared kernel, with no production caller yet. Delivers
the mechanism of `engineering:one-write-entry`, `engineering:database-scoped-units`, `engineering:read-units`, and
`engineering:declared-locks`; shaped by `decision:runner-transactions/database-scoped-token` and
`decision:runner-transactions/one-daemon-per-database`. Spec [unit-of-work.md](../spec/unit-of-work.md),
[locks.md](../spec/locks.md#how-each-lock-is-taken), and [locks.md](../spec/locks.md#offline-units).

## Change

- `runner/transactions.py` holds `RunnerReadTransaction`, `RunnerTransaction`, `LockedRunnerTransaction`,
  `IRunnerTransactions`, and `IRunnerReadUnits`.
- `runner/store/internal/transactions.py` holds the openers, `connection_for`, `connection_in`, and `lock_leases`, which
  refuses a lease its `UPDATE` matches no row of; a unit's `lock_set` takes `lock_keys`, then `lock_leases`, through
  `graduate`.
- `RunnerStoreConnections.same_database` compares engines.
- The host opener is registered at host lifetime over the unbound connections, each runner's opener in its runner scope
  over its bound connections, and the offline opener by `store/store_files.py` for a stopped host's store.

## Acceptance

- `tests/component/runner/store/test_transactions.py` covers, through `connection_for` and `connection_in` with a test
  participant on SQLite: rollback of two participants' writes, a runner-scoped and a host-scoped write rolled back
  together, foreign, stale, cross-database, and superseded tokens, a unit joined by another runner's participant,
  graduation after a statement or twice, coverage of a key and a lease, a lease lock on the host opener, a lease of
  another runner, the offline unit, a read unit refused for a write, a write unit accepted for a read, and one snapshot
  across two reads ([proof.md](../spec/proof.md#component-tests-sqlite-every-pull-request)) (`blizzard:component-test`).
- Invalid tokens and declarations fail before the refused operation issues SQL. A missing or other runner's lease fails
  on the unmatched lock `UPDATE`; the unit rolls back, including any newly created lock rows
  (`blizzard:component-test`).
