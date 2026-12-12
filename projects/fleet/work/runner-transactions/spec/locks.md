# Runner locks

The runner's lock vocabulary, its order, how each lock is taken on each dialect, and what covers each runner decision.
Delivers `engineering:declared-locks` and `engineering:decisions-covered`. Paths are under
`blizzard/src/blizzard/runner/`, store adapters under `store/internal/`, measured on `master` at `a62906fbe`.

## Domain

```python
# runner/transactions.py                                                engineering:declared-locks
class RunnerLock(StrEnum):
    """Every lock namespace, in acquisition rank: a unit takes keys by (rank, key), then leases sorted."""
    HOSTING = "hosting"              # the hosted-runner set: admission, join, add, retire
    HOST_SETTINGS = "host_settings"  # the host settings record
    HOST_RECORDS = "host_records"    # one host record kind: key "workspace" | "subscription"
    RUNNER = "runner"                # one runner's identity, settings, takeovers, local brakes: key runner_id

@dataclass(frozen=True)
class RunnerLockKey:
    namespace: RunnerLock
    key: str
    def __lt__(self, other: "RunnerLockKey") -> bool: ...   # by (rank of namespace, key)

def hosting_lock() -> RunnerLockKey: ...
def host_settings_lock() -> RunnerLockKey: ...
def host_records_lock(kind: RecordKind) -> RunnerLockKey: ...
def runner_lock(runner_id: str) -> RunnerLockKey: ...

# A lease lock is declared through lock_set(leases=[lease_id]), not a key: it locks the lease's own row.
```

The rank puts the host-wide locks before any runner's, and any runner's before any lease's. Within `HOST_RECORDS` the
key order is `subscription`, then `workspace`, the reverse of today's apply; no other unit locks both kinds, so the
change opens no deadlock. Every builder lives in the domain beside the port that needs it. A store method that requires
a key builds it with the domain builder only to check coverage, as
`connection_for(self._store, transaction,
key=runner_lock(self._store.bound_runner_id()))`; a store never declares a
lock.

## Interfaces

### How each lock is taken

| Lock                   | Form                                                                                                                                                     | SQLite                                                      | Postgres                                                |
| ---------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------- | ------------------------------------------------------- |
| keys (every namespace) | `store_locks` row: select, insert under a savepoint if absent, then no-op `UPDATE`                                                                       | held by `BEGIN IMMEDIATE` already; the statements still run | row lock until the unit ends, absent resource included  |
| `leases=[id]`          | no-op `UPDATE leases SET lease_id = lease_id WHERE lease_id = :id` through the opener's bound `store.update(leases)`, today's `LeaseLockStore` statement | as above                                                    | row lock; the lease row exists before any unit locks it |

```python
# runner/store/internal/host_lock_store.py — HostLockStore, a HostStores member (bzh:host-stores-confined)
class HostLockStore:                                                    # engineering:declared-locks
  def lock_keys(self, conn: Connection, keys: Sequence[RunnerLockKey]) -> None:
    """For each key in rank order: create its store_locks row under a savepoint if absent (an IntegrityError from a
    concurrent creator is swallowed), then lock it with a no-op UPDATE. The hub's lock_keys form, over the runner's
    table. The host opener and each runner's opener reach it through HostStores."""

# runner/store/internal/transactions.py
def lock_leases(conn: Connection, store: RunnerStoreConnections, lease_ids: Sequence[str]) -> None:
    """A no-op UPDATE of each lease row, in sorted order, through store.update(leases); store is the opener's, bound
    to the runner whose leases they are (unit-of-work.md). Raises TransactionMisuse when an UPDATE matches no row: the
    lease is not the opener's runner's, or does not exist, and the unit would otherwise hold no lock it declared."""
```

Coverage is checked on every dialect: `connection_for(…, key=)` and `(lease=)` refuse a unit that did not declare the
resource, so a SQLite test catches a missing declaration that only Postgres would race on.

### Decisions and their cover

Every runner write that reads before it writes was audited at `a62906fbe`. A select-first `begin()` block is not
serialized even on SQLite, because pysqlite's deferred `BEGIN` takes the writer lock only at the first write
(`foundation/store/read_transaction.py:3-5`). So the races marked *today: none* below hold on both dialects, not only on
Postgres.

Decisions that declare a lock (original measurements except where updated to `9b29215a1`):

| Decision                                             | Today                                                                                                                                                                                                                                                                                                                                                                   | Declares                                                                                                                                                                                                                                                                                                                          |
| ---------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| A declaration admitted vs. the outcome captured      | `LeaseLockStore.locked` (`judgement.py:694`, `git_commit_declaration.py:160`, `operator/attachments.py:130`)                                                                                                                                                                                                                                                            | `leases=[lease_id]`                                                                                                                                                                                                                                                                                                               |
| Takeover open                                        | `locked_takeover` rechecks the open takeover, pending recovery and current scope (`lifecycle/takeover.py:677–684`, `9b29215a1`)                                                                                                                                                                                                                                         | `runner_lock(runner_id)`; retain those refusals, re-read liveness, active lease, pending submission and requeue, and derive the fence from current epoch under the lock. Resolve harness availability before the unit; refuse a changed scope.                                                                                    |
| Lease mint's epoch                                   | none: `latest_epoch + 1` is read before `record_mint`'s transaction (`lifecycle/spawn.py:802,828`), and `latest_epoch` folds in the takeover's `fence_epoch`, written from the API thread                                                                                                                                                                               | `runner_lock(runner_id)`; the epoch is read inside the mint unit                                                                                                                                                                                                                                                                  |
| Requeue mark                                         | Identity lock (`requeue_store.py:58–109`, `9b29215a1`)                                                                                                                                                                                                                                                                                                                  | `runner_lock(runner_id)`; re-read open takeover and pending marks; retain recovery, release, held-binding and escalation guards in the unit.                                                                                                                                                                                      |
| Ask creation                                         | Identity lock (`ask_store.py:153`, `9b29215a1`)                                                                                                                                                                                                                                                                                                                         | `runner_lock(runner_id)`; `leases/asks.py` opens the unit. `record_ask` and `record_requeue` require coverage; keep active-lease and pending recovery/release checks with the insert.                                                                                                                                             |
| Binding recovery and lease-less release              | `locked_takeover` (`lifecycle/binding_recovery.py:348,470,531`, `9b29215a1`)                                                                                                                                                                                                                                                                                            | `runner_lock(runner_id)`; keep eligibility, takeover, ask and held-binding rechecks with the corresponding intent or guarded completion. Keep hub and provider calls outside the unit.                                                                                                                                            |
| Local pause, lift, and the ceiling's self-engagement | `locked_brakes`, identity row (`throttle/pause.py:360,369`); locks nothing on Postgres for a runner with no identity row                                                                                                                                                                                                                                                | `runner_lock(runner_id)`                                                                                                                                                                                                                                                                                                          |
| Runner settings write and seed                       | `_lock_identity`, identity row (`settings_store.py:149,179`); refuses a runner with no identity row                                                                                                                                                                                                                                                                     | `runner_lock(runner_id)`; the write keeps the identity check, now a read under the lock                                                                                                                                                                                                                                           |
| Host settings write and seed                         | `HostSettingsRecord.lock`, `host_settings` row, inserted at revision 0 when absent (`host_settings_store.py:142,171`); two first writers race the insert on Postgres                                                                                                                                                                                                    | `host_settings_lock()`; the write keeps the insert-if-absent, now under the lock                                                                                                                                                                                                                                                  |
| Host record apply and create, one kind               | the settings apply's `lock_locked` locks every row of the kind (`host_record_store.py:51`), locking nothing on Postgres when the kind has no rows; the plain `apply` (`:48`), which the host records service and seed call, takes no lock. A racing create loses on the primary key with an `IntegrityError`, not `RecordExists` (`:61-81`)                             | `host_records_lock(kind)`; the create's existence read is under it and refuses `RecordExists`                                                                                                                                                                                                                                     |
| Settings apply                                       | all of the above it touches, in order (`host_settings_apply_store.py:81-85`)                                                                                                                                                                                                                                                                                            | `host_settings_lock()`, both `host_records_lock`s, each `runner_lock`. While a standalone settings write declares its key and the apply still holds its handle, the apply's `lock_locked` takes the same keys through `lock_keys` on the handle's connection before its row locks, so the two exclude each other on Postgres      |
| Admission, join, add                                 | `HostedRunnerService._adding` (`hosting/service.py:129-137`) serializes the name check and the hub mint, both before any store write; SQLite's writer lock covers `_host_locked`'s select-then-insert (`host_hosted_runner_store.py:171`)                                                                                                                               | `hosting_lock()`, plus `runner_lock` of the runner admitted, covering the hosted-set read and the host write; `named_runners` read inside the unit. The name check and the mint stay under `_adding` (`decision:runner-transactions/in-process-exclusions`)                                                                       |
| Retire, operator and hub-noticed                     | none: `retire` checks a stale object (`hosting/service.py:179`), calls the hub, and `append_fact` appends unconditionally (`host_hosted_runner_store.py:111-114`); `HubNoticedRetirement.record_retired` (`hosting/retirement.py:42`) checks, hosts, and appends under a bare `begin()` (`host_hosted_runner_store.py:103-110`), racing it. Two retires write two facts | `hosting_lock()` over both appends, each re-reading the retired state inside the unit and appending none when retired. The operator's hub call stays before the unit, as today, so two concurrent operator retires may still both call the hub, which is idempotent; holding the unit across it would move `_CP_RETIRE_AFTER_HUB` |

Decisions that need no lock, by a version condition or a unique key (`bzh:write-reestablishes-read`):

| Decision                                                                                                                                      | Cover                                                                                                                                                                                                                                      |
| --------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Hub-token replace (`host_hub_token_store.py:87`)                                                                                              | Retries a lost first-insert race as a replacement, pinned by `test_a_first_replace_losing_the_insert_race_writes_the_next_revision` (`tests/component/runner/store/test_hub_token_store.py:104`)                                           |
| Hub-token seal if absent (`host_hub_token_store.py:65-73`)                                                                                    | Primary key; `IntegrityError` is returned as already sealed                                                                                                                                                                                |
| The sequence seam's counter advance (`base.py:313`)                                                                                           | The `UPDATE` locks its own counter row until commit, so seq order is commit order; the first allocation inserts under a savepoint and re-advances on `IntegrityError`                                                                      |
| Host record edit and lifecycle fact (`host_record_store.py:74-81`)                                                                            | Revision compare-and-set, raising `SettingsRevisionConflict`                                                                                                                                                                               |
| Runner settings `if_match` (`settings_store.py:169-181`)                                                                                      | Revision compare-and-set, under the runner lock above                                                                                                                                                                                      |
| JWT replay cache (`host_jti_cache_store.py:26-35`)                                                                                            | Primary key `jti`; `IntegrityError` is the replay                                                                                                                                                                                          |
| Outbound ack and prune (`outbound_store.py:115-150`)                                                                                          | `acked_at IS NULL` predicate                                                                                                                                                                                                               |
| Graph artifact rows (`host_graph_artifact_store.py:36-60`)                                                                                    | Today: select then insert, the `(graph_id, name)` key unhandled, so two runners' ticks minting on one graph abort the loser's mint. Becomes: insert under a savepoint, `IntegrityError` read as present, as the counter seam does          |
| Lease token re-mint (`token_store.py:55-60`), from the tick's spawn (`lifecycle/spawn.py:773`) and the takeover (`takeover_store.py:149-155`) | Today: delete then insert, which on Postgres fails the second writer on the `lease_tokens` key. Becomes: update, else insert under a savepoint, and a writer losing the insert updates; the last writer's token stands, as on SQLite today |
| Workspace prompt set (`host_workspace_prompt_store.py:27-45`)                                                                                 | Today: select then insert or update, the key unhandled. Becomes: update, else insert under a savepoint, and a writer losing the insert updates; the last writer's prompt stands, as on SQLite today                                        |

The remaining read-then-write sites have one writer, so they decide nothing another writer can race. Each runner's tick,
its API-requested ticks, and its trace sweep are serialized by `RunnerStepper._tick_lock` (`loop_wiring.py:634`) and the
sweep's `_trace_lock`; the host tick is one thread; the pool draw holds `bzh:pool-acquisition-exclusive`, in process
(`decision:runner-transactions/in-process-exclusions`). This covers the spawn, usage, overload, check,
invocation-boundary, elicitation, transcript-ledger, environment-release, hub-pause, route-token, served-projects,
host-lane high-water, credential-renewal, and trace-cursor writes. A change that gives one of them a second writer
declares a lock for it. The transfer stores run only against a stopped host.

Two reads stay outside any unit by design. The daemon liveness stamp (`host_daemon_liveness_store.py:30-40`) may write
two rows on a first stamp, and readers take `max(alive_at)`. The dormant start reads the brakes in the tick
(`lifecycle/dormant.py:390-421`), so a pause landing mid-tick takes effect on the next tick.

## Offline units

The transfer copy and removal run while the host is stopped and its directory is held (`runner/cli/store_guard.py:91`),
so no other writer exists (`decision:runner-transactions/one-daemon-per-database`), and they may face a store behind
head that lacks `store_locks`. They alone open units through the offline opener:

```python
# runner/transactions.py                                                engineering:transfer-two-units
class IRunnerOfflineUnits(Protocol):
    def begin(self) -> AbstractContextManager[LockedRunnerTransaction]:
        """One write unit that takes no lock and that connection_for treats as covering every key and lease."""
    def read(self) -> AbstractContextManager[RunnerReadTransaction]:
        """One read-only unit, as IRunnerReadUnits.read."""
```

A `lock_set` on an offline unit raises `GraduationError`, as on any graduated unit; no domain service that declares a
lock runs on one. Every other stopped-host CLI path judges its store current first and opens the ordinary host opener
([handles.md](./handles.md#standalone-locked-writes)).

## Data

Extend the single runner migration head current at landing. The colocated revision test upgrades a populated parent,
checks that its facts survive and the new table is empty, then downgrades and checks only the new table disappears. Use
the shared backend fixtures when available.

```sql
-- runner store revision: expansion only (bzh:store-expand-contract)        decision:runner-transactions/lock-rows
CREATE TABLE store_locks (
    namespace VARCHAR NOT NULL,   -- RunnerLock value
    key       VARCHAR NOT NULL,   -- '' for a namespace with one lock
    PRIMARY KEY (namespace, key)
);
-- schema.py: info={"scope": "host", "transfer": HOST_TRANSFER_NONE}
-- No row is seeded; a unit creates each on first lock. Rows carry no fact and are never read for one, so a copy
-- carries none and a removal deletes none. contracts/store/runner.json gains the table.
```
