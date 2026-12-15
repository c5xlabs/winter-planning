# Runner transactions engineering

Engineering requirements for `epic:runner-transactions`.

## What already holds

The original inventory and its line references are from `a62906fbe`. The publication baseline is `master` at
`9b29215a1`: binding recovery now joins existing units, asks and requeues also lock the identity row, and the runner
migration chain reaches `20261210_1000_usage_effort`. The current participation and exclusion changes are in
[handles.md](./spec/handles.md) and [locks.md](./spec/locks.md).

Original measurements:

- One host daemon serves one runner database, SQLite or Postgres by `db_url` alone, through one `Engine` per process
  (`runner/store/internal/host_infrastructure.py:19`). Every runner the host holds reads and writes that database
  through its own `RunnerStoreConnections`, bound to the runner over the shared engine
  (`runner/store/runner_bound.py:20`). The offline CLI opens the store only while the host is stopped and its directory
  is held (`runner/cli/store_guard.py:91`).
- Seven families share a transaction between repositories. Five pass a handle each member recovers with an unchecked
  `cast` and no liveness, store, or coverage check: admission, settings apply, transfer, removal, and the pause brakes.
  Two pass a checked unit: the lease unit, checked for liveness, minting store, and the lease it locked
  (`runner/store/internal/base.py:62`), and the takeover unit, checked for liveness and minting store (`:85`).
  [handles.md](./spec/handles.md) lists every member.
- The settings apply's `held()` wraps a read transaction's connection in the write handle
  (`runner/store/internal/host_settings_apply_store.py:133`).
- Every lock is a no-op `UPDATE`: of the lease row, the runner's identity row, every row of a host record kind, or the
  host settings row, which `HostSettingsRecord.lock` inserts at revision 0 when absent
  (`runner/store/internal/host_settings_record.py:37`). On Postgres a no-op `UPDATE` matching no row locks nothing, so a
  host record kind with no rows, and two first writers of host settings, take no lock there. The identity-row lock
  refuses a runner with no identity row (`runner/store/internal/settings_store.py:113`).
- Two in-process locks exclude writers the store does not: `HostedRunnerService._adding` serializes runner adds
  (`runner/hosting/service.py:129`), and `bzh:pool-acquisition-exclusive` serializes the pool draw.
- `RunnerStoreConnections.begin()` is a bare `engine.begin()` (`runner/store/scoped.py:224`): pysqlite's deferred
  `BEGIN` on SQLite, `READ COMMITTED` on Postgres. No runner unit sets an isolation level or `BEGIN IMMEDIATE`.
- Seven store methods write a table another area's adapter owns in the transaction of their own write: the lease mint,
  closure, and two spawn records, the takeover record, the served-projects answer, and the host lane's usage attempt.
  [adapters.md](./spec/adapters.md) lists them.
- Every outbox and sequenced-fact row is inserted through `base.py`'s seam, which advances its counter on the caller's
  connection; `test_every_outbox_row_is_inserted_through_the_seam` and
  `test_every_sequenced_fact_row_is_inserted_through_the_seam` (`tests/guards/test_layering.py:1166,1174`) pin it.
- No runner store adapter publishes an event; a lease-unit caller announces its outbound facts after the unit commits
  (`runner/lifecycle/judgement/judgement.py:699`).
- `bzh:transaction-participation` scopes itself to the hub and names the runner store outside it;
  `bzh:host-stores-confined` admits four cross-kind writes: the external-usage attempt, the transfer copy and removal,
  the admission, and the settings apply.
- Every runner test runs on SQLite. The runner's Postgres evidence is the store-baseline reflection leg and the manual
  `blizzard:manual-postgres-runner-migrations`; `gaps.md` records that the lease-row lock, the counter allocation, and
  runner settings compare-and-set have no Postgres proof.
- The hub's unit of work (`hub/store/transactions.py`) separates generic mechanics (unit bookkeeping, statement
  accounting, single graduation, sorted acquisition, token checks, `create_in_unit`) from hub vocabulary (chunk, keyed,
  and hub locks; the tenant-open guard; tenant scope). `foundation/store/` holds no unit-of-work code today.

## Brief requirements

- engineering:announce-after-commit — No runner store write publishes; an event for a unit's writes is published by its
  caller after the unit commits. Serves `product:one-way-to-write`.

## Shared unit kernel (engineering:shared-unit-kernel)

The dialect- and process-neutral mechanics of a unit of work live once, in `foundation/store/`, and both the hub and the
runner build their units on them: unit lifetime, statement accounting, single graduation, sorted acquisition, token
checks, and the optional-token resolution. Moving the hub onto the kernel changes no lock it takes, no statement it
runs, and no error it raises. Serves `product:one-way-to-write`; `decision:runner-transactions/shared-unit-kernel`.

Acceptance:

- `tests/component/hub/store/test_transactions.py` passes unchanged against the hub on the kernel.
- No module under `runner/` imports from `hub/`, and none under `hub/` imports from `runner/`.

## One write entry (engineering:one-write-entry)

`IRunnerTransactions.begin` opens every runner write that spans repositories, and its single lock declaration is the
only way a runner unit takes a lock. A repository write joins a caller's unit when given one and opens its own short
write otherwise; a write correct only under a lock requires a locked unit. The five unchecked handle types, the lease
and takeover unit types, and every `*_locked` method are removed, each folded into the plain method it shadowed. What a
lock call does beyond locking stays with the write it served, under the declared lock: the host settings write creates
its row when absent, and a runner settings write refuses a runner with no identity row. Serves
`product:one-way-to-write`.

Acceptance:

- No `*_locked` method remains under `runner/store/` or on a repository Protocol, and no type
  [handles.md](./spec/handles.md) removes remains under `runner/`.
- No store adapter opens a transaction and calls another adapter inside it.

## Units are database-scoped (engineering:database-scoped-units)

A runner unit is valid for every repository over the database it was opened on, whatever runner each repository is bound
to, and for no other database. A token from another database, from a closed unit, or not minted by the runner store
raises `TransactionMisuse` before any statement runs. Runner binding stays a statement-scoping concern: a repository
bound to runner A, joining a unit, still reads and writes only A's rows. Serves `product:one-way-to-write`;
`decision:runner-transactions/database-scoped-token`.

Acceptance:

- One unit carries a host settings write and two runners' settings writes, and they commit or roll back together.
- A unit opened on one database is refused by a repository over another, and nothing is written.

## Locks declared before reading (engineering:declared-locks)

A runner decision that must win exactly once declares every lock it reads under in one `lock_set` before its first
statement, and every repository method correct only under a lock refuses a unit that does not cover its resource. Locks
are taken in one fixed order ([locks.md](./spec/locks.md)), so no two units deadlock on each other. A lock on a resource
whose row may be absent is a lock row, created on demand, so it locks on Postgres even before the resource exists.
Serves `product:postgres-writes-hold`; `decision:runner-transactions/declared-locks`,
`decision:runner-transactions/lock-rows`.

Acceptance:

- A `lock_set` after a statement, or a second `lock_set`, raises `GraduationError`.
- Every write that today follows a no-op `UPDATE` lock takes a declared lock covering the same resource.
- A unit locking a host record kind with no rows excludes a second unit locking that kind, on Postgres.

## Decisions covered on Postgres (engineering:decisions-covered)

Every runner write that decides from a read taken in its own transaction either declares a lock covering what it read or
conditions its write on a version or monotonic token it read (`bzh:write-reestablishes-read`); none relies on SQLite's
writer lock alone. A write with one writer by construction (one runner's serialized tick, the host tick) needs neither;
[locks.md](./spec/locks.md) names its writer and records the decision audit through `9b29215a1`, including recovery,
release, asks, and requeues. Serves `product:postgres-writes-hold`.

Acceptance:

- Every decision in locks.md's declared-lock table declares the lock it names, and every one in its no-lock table keeps
  or gains the condition or key it names.
- A takeover opened while the tick mints a lease for the same runner never shares the lease's epoch.
- Two concurrent first writes of a graph artifact, a lease token, or a workspace prompt both succeed or one gets a typed
  refusal; neither raises `IntegrityError`.

## Writer lock up front on SQLite (engineering:sqlite-writer-lock-first)

On SQLite a runner write unit holds the database writer lock from its opening `BEGIN`, so a unit that reads before it
writes never fails its first write with `SQLITE_BUSY` because another connection committed in between, which
`busy_timeout` does not retry. A runner read unit takes no writer lock.
`decision:runner-transactions/sqlite-begin-immediate`.

Acceptance:

- Two threads each open a unit, read, then write the same row: both commit, one after the other, and neither raises.

## Read units (engineering:read-units)

`IRunnerReadUnits.read` opens a read-only unit over one read transaction: every read joining it sees the database as of
one moment, and a write method refuses its token. A write unit's token is also accepted by every read. Serves
`product:one-way-to-write`.

Acceptance:

- A write repository method given a read unit raises `TransactionMisuse` and writes nothing.
- The settings export reads the host and every runner record through one read unit.

## Adapters stay apart (engineering:adapters-stay-apart)

No runner adapter writes a table another area's adapter owns. Each such write the seven multi-concept methods make is
handed back to the domain, which composes both repositories in one unit. The outbox and fact-counter seam in `base.py`
stays shared, and the transfer copy and removal stay one bulk write as declared exceptions
([adapters.md](./spec/adapters.md)). Serves `product:one-way-to-write`;
`decision:runner-transactions/shared-sequence-seam`, `decision:runner-transactions/bulk-transfer-exception`.

Acceptance:

- Outside the declared exceptions and the shared seam, no adapter under `runner/store/internal/` writes a table another
  area's adapter writes.

## Transfer is two units (engineering:transfer-two-units)

A copy between runner databases runs as a read unit on the source and a write unit on the destination, and it promises
no atomicity across the two. A failure before the destination commits leaves the destination unchanged; a failure after
leaves the source unchanged and the ingest record, written in the destination unit, is what a retry and the ingest's
crash points recover from. Neither the copy nor the removal declares a store lock: both run only from the offline CLI,
and a removal must run against a source store whose revision predates `store_locks`. Serves
`product:recovery-unchanged`; `decision:runner-transactions/transfer-composite`.

Acceptance:

- A copy that raises after its last destination write leaves the destination as it was before the copy.
- A removal from a store at the runner store's floor revision succeeds and writes no `store_locks` row.

## Crash points preserved (engineering:crash-points-preserved)

Every runner crash point registered at `9b29215a1` or added before conversion keeps its id, its reach site relative to
the commits around it, and its recovery, and every write `crash-correctness/runner.md` records as no-window stays inside
one unit. A conversion that moves a write into a domain-composed unit keeps every row the old transaction committed
inside the new one. Serves `product:recovery-unchanged`.

Acceptance:

- The crash sweep passes after each landing, and the crash-point id guard passes unchanged.
- `blizzard dev check-invariants` reports no breach on a store written by a build from before the epic and then by one
  from after it.

## Locking shown on Postgres (engineering:postgres-locking-proof)

A committed driver proves on Postgres what SQLite's writer lock makes true by construction: each declared lock excludes
a second unit declaring it, including a lock on an absent resource; locks on different keys do not exclude each other;
two units that lock overlapping sets in declaration order never deadlock; and the counter seam allocates without gaps
under concurrent writers. The driver runs nightly beside `blizzard:postgres-uow-concurrency`, never on a pull request or
a `master` push, and each gap it closes is removed from `gaps.md`. Serves `product:postgres-writes-hold`.

## Rules in final form (engineering:final-form-rules)

`bzh:unit-of-work`, `bzh:transaction-participation`, `bzh:transaction-graduation`, `bzh:store-exclusive-write`, and
`bzh:sibling-adapter-independence` name the runner as in scope, with no runner exception; `bzh:host-stores-confined`
admits only the declared exceptions this epic keeps; and the runner's store-side departures gain the hub's mechanical
gates ([gates.md](./spec/gates.md)). Serves `product:one-way-to-write`.

Acceptance:

- A gate fails on a `*_locked` store or port method, or on a type [handles.md](./spec/handles.md) removes.
- A gate fails on a runner store adapter importing another adapter, taking another repository's port, or writing a table
  another area owns.
