---
name: sqlite-writer-lock
code:
  - blizzard/src/blizzard/runner/store/scoped.py::RunnerStoreConnections.begin
  - blizzard/src/blizzard/foundation/store/read_transaction.py::read_transaction
external: github:paul-gross/blizzard#2741
---

# SQLite writer lock

Adds `write_transaction`, the write twin of `read_transaction`, and opens every runner write through it, so a runner
write on SQLite holds the writer lock from its `BEGIN`. Delivers `engineering:sqlite-writer-lock-first`; shaped by
`decision:runner-transactions/sqlite-begin-immediate`. Spec [unit-of-work.md](../spec/unit-of-work.md#shared-kernel).

## Change

- `foundation/store/write_transaction.py` adds `write_transaction(engine)`: `BEGIN IMMEDIATE` on SQLite, the engine's
  default on Postgres; commits on a clean exit, rolls back on raise.
- `RunnerStoreConnections.begin()` opens through it. Reads keep `read_transaction`.
- A guard test pins the runner ids `discover_crash_points()` lists to a committed list, which every later slice keeps
  passing ([proof.md](../spec/proof.md#crash-and-replay)).

## Acceptance

- Two threads that each open `RunnerStoreConnections.begin()` on one WAL SQLite file, read a row, then write it both
  commit in turn, and neither raises `SQLITE_BUSY` (`blizzard:component-test`).
- A read transaction held open on one thread does not delay a write unit on another (`blizzard:component-test`).
- The full crash sweep passes, and the crash-point id guard passes unchanged (`blizzard:crash-sweep`,
  `blizzard:unit-test`).
