# Runner transactions decisions

## In-process exclusions (decision:runner-transactions/in-process-exclusions)

**Decider:** product owner

The runner's in-process exclusions stay in process: `HostedRunnerService._adding`, which spans the add's name check and
its hub mint, and the pool draw's per-workspace acquisition lock (`bzh:pool-acquisition-exclusive`), which spans the
provider's environment acquisition. Each covers work outside the store, so a lock row would hold a unit open across a
network call or a provisioning step: on SQLite, with `BEGIN IMMEDIATE`, the whole database's writer lock, stalling every
other write on the host. One daemon per database (`decision:runner-transactions/one-daemon-per-database`) means an
in-process lock already excludes every writer that can exist. Declared locks cover the exclusions whose work is all in
the store.

## One daemon per database (decision:runner-transactions/one-daemon-per-database)

**Decider:** product owner

A runner database, on SQLite or Postgres, is written by one host daemon, plus the offline CLI while the host is stopped;
two daemons never share one. Runner locks therefore guard the daemon's own threads against each other, and a unit the
offline CLI opens needs no store lock.

## Declared locks on both dialects (decision:runner-transactions/declared-locks)

The runner declares its locks as the hub does, once per unit before any statement, with coverage checked on every write
that needs one, rather than relying on SQLite's database-wide writer lock, because Postgres is a supported runner
backend and its `READ COMMITTED` interleaves a read and a write of two daemon threads that SQLite would serialize.

## Writer lock at BEGIN on SQLite (decision:runner-transactions/sqlite-begin-immediate)

A runner write unit on SQLite opens with `BEGIN IMMEDIATE`, chosen over requiring every unit's first statement to be a
write, which is the runner's convention today. The convention holds only while every opener remembers it, and an
unlocked unit that reads first can still fail its first write with `SQLITE_BUSY` once another connection has committed,
which `busy_timeout` does not retry.

## Lock rows for absent resources (decision:runner-transactions/lock-rows)

A runner lock whose resource row may be absent, or which covers a set of rows, is a row in one host-scoped `store_locks`
table keyed by namespace and key, created on demand under a savepoint as the hub's `keyed_locks` are, while a lock on a
row known to exist, such as a lease, stays a no-op `UPDATE` of that row; a no-op `UPDATE` matching no row locks nothing
on Postgres, so the lock over a host record kind with no rows and the host settings row's first insert guard nothing
there today. A unique index alone was rejected because it refuses a duplicate insert but not a decision over derived or
append-only state, which most runner decisions are, and Postgres advisory locks because they have no SQLite form.

## A token is scoped to its database (decision:runner-transactions/database-scoped-token)

A runner unit's token is checked against the engine it was opened on, not against the runner its opener was bound to.
The settings apply already writes several runners' records on one connection, and an admission writes runner-scoped and
host-scoped rows together; a per-runner check would refuse both, while the statement guard already confines each
repository's statements to its own runner.

## Shared unit kernel (decision:runner-transactions/shared-unit-kernel)

The generic mechanics of the hub's unit of work move into `foundation/store/`, and the hub and the runner each build
their units on them with their own lock vocabulary, scope check, and opener. The alternatives were a runner-only copy,
which would fork the mechanics and let the two drift, and the runner importing the hub's unit, which would bring tenant
scope, the tenant-open guard, and the hub's lock tables into a store that has none of them.

## Transfer is a composite (decision:runner-transactions/transfer-composite)

A copy between runner databases stays a read unit on the source and a write unit on the destination, with no attempt at
a single transaction across them. The two are separate engines, often separate files; a two-phase commit would add a
coordinator for a write that the ingest record and its crash points already recover.

## The sequence seam stays shared (decision:runner-transactions/shared-sequence-seam)

The outbox and fact-counter seam in `base.py` stays a store-side helper every adapter calls on its own connection,
rather than a repository the domain composes. No decision reads the outbox, and a separate repository would let a caller
forget to pass its unit and commit a fact apart from the change it describes.

## Bulk transfer stays one adapter (decision:runner-transactions/bulk-transfer-exception)

The transfer copy and removal stay one adapter each writing every runner-scoped table, as declared exceptions of
`engineering:adapters-stay-apart`, because they move a runner's rows whole by schema reflection, table by table in
reference order, and no domain composition of per-concept repositories could keep that order or cover a table added
later. Their host-scoped members join the destination or source unit as ordinary repositories; both run only from the
offline CLI, so neither declares a store lock.
