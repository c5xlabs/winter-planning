# The runner unit of work

The shared kernel, the runner's opener and tokens, and how a repository joins a unit. Delivers
`engineering:shared-unit-kernel`, `engineering:one-write-entry`, `engineering:database-scoped-units`,
`engineering:sqlite-writer-lock-first`, and `engineering:read-units`. Paths are under `blizzard/src/blizzard/`, measured
on `master` at `a62906fbe`. Signatures are illustrative: they fix the contract, not the code.

## System

| Module                                     | Owner               | Holds                                                                               |
| ------------------------------------------ | ------------------- | ----------------------------------------------------------------------------------- |
| `foundation/store/units.py`                | shared              | Misuse errors, unit bookkeeping, statement accounting, graduation, `create_in_unit` |
| `foundation/store/write_transaction.py`    | shared              | `write_transaction(engine)`, the write twin of `read_transaction(engine)`           |
| `hub/domain/kernel/transactions.py`        | hub                 | Hub Protocols, unchanged; re-exports the misuse errors from the kernel              |
| `hub/store/transactions.py`                | hub                 | Hub opener, lock vocabulary, tenant scope check, built on the kernel                |
| `runner/transactions.py`                   | runner              | Runner domain Protocols: tokens, openers, lock keys                                 |
| `runner/store/internal/transactions.py`    | runner              | Runner opener, `connection_for`, `connection_in`, built on the kernel               |
| `runner/store/internal/host_lock_store.py` | runner, host member | Key-lock acquisition over the host-scoped `store_locks` ([locks.md](./locks.md))    |

`runner/` never imports `hub/`, and `hub/` never imports `runner/`; both import `foundation/store/`.

## Domain

### Shared kernel

```python
# foundation/store/units.py                                             engineering:shared-unit-kernel
class TransactionMisuse(RuntimeError): ...          # moved from hub/domain/kernel/transactions.py
class GraduationError(TransactionMisuse): ...       # likewise; the hub module re-exports both

class UnitState:
    """One open unit: its connection, the store scope that opened it, and its graduation bookkeeping."""
    conn: Connection
    scope: object               # opaque to the kernel; each store compares its own
    active: bool                # False once the opening block exits, committed or not
    statements: bool            # set by the before_cursor_execute listener
    graduated: bool

@contextmanager
def accounted(conn: Connection, scope: object) -> Iterator[UnitState]:
    """Track statements on conn for the block; mark the unit inactive on exit, however it exits."""

def graduate(unit: UnitState, acquire: Callable[[Connection], None]) -> None:
    """Raise TransactionMisuse when inactive, GraduationError after a statement or a prior graduation;
    else mark graduated and run acquire (which takes locks in the caller's declared order)."""

def create_in_unit(conn, insert, *, holder, taken) -> None: ...   # moved unchanged from hub/store/transactions.py
```

The hub's `_Unit`, `lock_set` guards, and `before_cursor_execute` wiring (`hub/store/transactions.py:27-100`) become
calls into `accounted` and `graduate`; its lock vocabulary, `TENANT_LIFECYCLE` check, tenant-open opener, and
`same_store_and_scope` check stay in the hub.

```python
# foundation/store/write_transaction.py                                 engineering:sqlite-writer-lock-first
@contextmanager
def write_transaction(engine: Engine) -> Iterator[Connection]:
    """One write transaction: on SQLite opened with BEGIN IMMEDIATE, so the writer lock is held before the first
    statement; on Postgres the engine's default READ COMMITTED. Commits on a clean exit, rolls back on raise."""
```

`RunnerStoreConnections.begin()` (`runner/store/scoped.py:224`) opens through `write_transaction`, so a runner write not
yet moved onto a unit also takes the writer lock at its `BEGIN`. Reads keep `read_transaction`, which takes none.

### Runner tokens

```python
# runner/transactions.py                                                engineering:one-write-entry
class RunnerReadTransaction(Protocol):
    """An open unit a read joins through transaction=: a read-only unit, or a write unit."""

class RunnerTransaction(RunnerReadTransaction, Protocol):
    """An open write unit, opaque to the domain. Declares its locks once, before any statement."""

    def lock_set(
        self, *, keys: Sequence[RunnerLockKey] = (), leases: Sequence[str] = ()
    ) -> "LockedRunnerTransaction": ...
    # Taken in order: keys by (namespace rank, key), then leases sorted (locks.md).

class LockedRunnerTransaction(RunnerTransaction, Protocol):
    """A graduated unit; every lock_* on it raises GraduationError."""

    @property
    def locked(self) -> bool: ...

class IRunnerTransactions(Protocol):
    def begin(self) -> AbstractContextManager[RunnerTransaction]:
        """One write unit over the host's database; commits on clean exit, rolls back on raise."""

class IRunnerReadUnits(Protocol):
    def read(self) -> AbstractContextManager[RunnerReadTransaction]:
        """One read-only unit over one read transaction; always rolls back."""
```

`RunnerLockKey` and `RunnerLock` are defined in [locks.md](./locks.md).

Each opener is built over a `RunnerStoreConnections`, as every adapter is. The host opener, registered at host lifetime
over the host's unbound connections, opens the units of host-area code: the settings apply, the admission, and the
hosted-runner writes. A runner's opener, registered in its runner scope over its bound connections, opens the units of
that runner's own code. Every repository over the host's engine, runner-bound or host, joins either. A lease lock is a
runner-scoped statement, so `lock_set(leases=…)` on a unit from the unbound host opener raises `TransactionMisuse`
before any statement; key locks need no binding. A third, `IRunnerOfflineUnits`, opens the transfer copy's and removal's
units, which take no lock and cover every resource ([locks.md](./locks.md#offline-units)).

## Interfaces

### Resolving a token

```python
# runner/store/internal/transactions.py                                 engineering:database-scoped-units
def connection_for(
    store: RunnerStoreConnections,
    transaction: RunnerTransaction,
    *,
    lease: str | None = None,
    key: RunnerLockKey | None = None,
) -> Connection:
    """The unit's connection, for a write. Raises TransactionMisuse, before any statement, when the token:
    - was not minted by runner/store/internal/transactions.py,
    - is inactive (its block has exited),
    - was opened on another database: not store.same_database(unit.scope),
    - was superseded by graduation (the unlocked token of a graduated unit),
    - does not cover lease= or key= when either is given."""

def connection_in(
    store: RunnerStoreConnections,
    transaction: RunnerReadTransaction | None,
    operation: str,
    *,
    write: bool = False,
) -> AbstractContextManager[Connection]:
    """The caller's unit when one is passed (a read-only unit only for a read), else a fresh write_transaction
    (write=True) or read connection that closes with the operation."""
```

```python
# runner/store/scoped.py                                                engineering:database-scoped-units
class RunnerStoreConnections:
    def same_database(self, other: "RunnerStoreConnections") -> bool:
        """Whether both address the one engine; the runner binding is not compared."""
        return self._engine is other._engine
```

The scope a runner unit records is the opener's `RunnerStoreConnections`; the check compares engines, so a repository
bound to runner A and one bound to runner B both resolve a unit opened on their host's engine, whichever opener opened
it, and a store opened on another file does not.

### How a repository method declares participation

```python
# A write correct alone: joins a unit when given one, else opens its own short write.
def record_usage(self, usage: UsageFact, *, transaction: RunnerTransaction | None = None) -> int: ...

# A write correct only under a lock: required, no default; the body passes its resource to connection_for.
def record_attachment(self, attachment: NewAttachment, *, transaction: LockedRunnerTransaction) -> None: ...
#     conn = connection_for(self._store, transaction, lease=attachment.lease_id)

# A write that must share its caller's unit but needs no lock: required, unlocked (the transfer's members).
def record_host_ingest(self, ingest: HostIngest, *, transaction: RunnerTransaction) -> None: ...

# A read a decision depends on: joins a write or a read-only unit.
def attachments_for_lease(self, lease_id: str, *, transaction: RunnerReadTransaction | None = None) -> list[Attachment]: ...
```

A write correct only under a lock has no unlocked form: each caller that calls it alone opens its own unit
([handles.md](./handles.md#standalone-locked-writes)). The store checks coverage by building the key it requires with
the domain builder ([locks.md](./locks.md)).

The keyword is `transaction` throughout, as on the hub; the lease unit's `unit=` keyword is renamed with its methods. No
method name carries the lock.

### Errors

| Error               | Raised when                                                                        | Caught by |
| ------------------- | ---------------------------------------------------------------------------------- | --------- |
| `TransactionMisuse` | A token is foreign, inactive, from another database, superseded, or under-covering | Nobody    |
| `GraduationError`   | `lock_set` after a statement, or a second `lock_set`                               | Nobody    |
| `TransactionMisuse` | A write method is handed a read-only unit                                          | Nobody    |

All three are programming errors: they raise before a statement runs, except `lock_leases`' refusal of a lease its
`UPDATE` matched no row of, which raises after that one statement, and the unit rolls back as the exception leaves its
block. `LeaseUnitMisuse` and `TakeoverUnitMisuse` are removed with their units.

## Flows

### A locked decision

```python
# runner/lifecycle/takeover.py, the takeover open, in target form
with self._transactions.begin() as transaction:
    locked = transaction.lock_set(keys=[runner_lock(self._runner_id)])            # before any statement
    refuse_open_takeover(chunk_id, self._takeover.open_takeover_for_chunk(chunk_id, transaction=locked))
    ...  # refuse pending recovery or changed scope; re-evaluate admission and fence on locked reads (locks.md)
    opened = self._takeover.record_takeover(..., transaction=locked)
    self._tokens.record_lease_token(..., transaction=locked)                      # adapters.md: out of record_takeover
# commit; crash point takeover.after-open.before-kill is reached after this block, as today
```

### Rollback across participants

A raise anywhere in the block, from the domain or from any participant, rolls back every participant's writes; nothing
in a unit commits on its own. A participant never calls `commit`, `begin`, or `begin_nested` on the unit's connection,
except `create_in_unit`'s savepoint.

### Nesting

A unit does not nest. A domain operation that runs inside a unit and calls a repository passes the unit's token; a
repository method given a token never opens a second unit, and a domain service that may run inside a caller's unit
takes `transaction` itself rather than opening `begin()`. A savepoint is used only for an insert that may lose a key
race (`create_in_unit`, the counter seam's first allocation).

### Publishing

A unit returns what it changed, and its caller publishes after the block exits. A runner store adapter holds no
publisher (`engineering:announce-after-commit`); a domain caller that enqueues outbound facts on a unit announces them
after the unit commits, as `judgement.py:699` does today.
