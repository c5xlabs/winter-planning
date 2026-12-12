# Transfer and removal

How a copy between runner databases and a removal from one run on the unit of work. Delivers
`engineering:transfer-two-units`. Paths are under `blizzard/src/blizzard/runner/`, store adapters under
`store/internal/`, measured on `master` at `a62906fbe`.

## System

| Caller                                                                                 | Source            | Destination        | Crash points around it                                                                  |
| -------------------------------------------------------------------------------------- | ----------------- | ------------------ | --------------------------------------------------------------------------------------- |
| `transfer/ingest.py:365` (ingest), then `:383` removal                                 | another host file | this host's store  | `ingest.after-copy.before-config` (`:87`), `ingest.after-config.before-removal` (`:91`) |
| `runtime.py:293` (`Runtime.reset_runner`, `store reset --runner`), then `:298` removal | this host's store | a new archive file | none; `crash-correctness/runner.md` records the reset as no-window                      |

Both reach the stores through `transfer/runner_stores.py:74,89` and `store/store_files.py:108-129`, which open the two
engines per call while the host is stopped. Source and destination are different engines, so no unit spans them. The
source may be a store behind the schema's head, which is why the removal reflects the tables it holds
(`runner_transfer_store.py:145-147`) and guards its host drops on the table existing.

## Interfaces

`IRunnerBoundStores.copy_runner` and `.remove_runner_rows` (`transfer/runner_stores.py:74,89`) keep today's signatures,
so `transfer/ingest.py` and `runtime.py` do not change. What changes is beneath them: `transfer/moving.py`'s
`RunnerMove` implements `IRunnerBoundStores`, opening the units itself, and the store adapters only take tokens. It
reaches each store file through a store-side factory, today's `RunnerBoundStoreFiles` (`store/store_files.py:108-129`)
narrowed to opening engines:

```python
# transfer/runner_stores.py — the port RunnerMove depends on             engineering:transfer-two-units
class IRunnerStoreFile(Protocol):
    units: IRunnerOfflineUnits                       # locks.md#offline-units
    removal: IRunnerRowRemoval
    host_ingest: IWriteHostIngestRepository
    carried: IReadCarriedHostRows
    hosted: IWriteCarriedHosting
    hub_tokens: IWriteCarriedHubTokenRepository
    names: IReadRunnerNames

class IRunnerCopyFiles(Protocol):
    source: IRunnerStoreFile
    destination: IRunnerStoreFile
    transfer: IRunnerTransfer  # bound to this exact pair of engines

class IRunnerStoreFiles(Protocol):
    def open(self, url: str, runner_id: str) -> AbstractContextManager[IRunnerStoreFile]:
        """Open one bound store for removal; dispose its engine on exit."""

    def open_copy(self, source_url: str, destination_url: str, runner_id: str) -> AbstractContextManager[IRunnerCopyFiles]:
        """Open each engine once, bind its repositories and units, and dispose both on exit."""
```

```python
# transfer/rows.py — domain ports                                      engineering:transfer-two-units
@dataclass
class RowCopy:
    """One copy's surrogate keys: table -> source key -> destination key. Filled by the bulk copy and by
    merge_host_rows's appended rows, read by remapped(); copy state, never a transaction."""
    runner_id: str
    issued: dict[str, dict[int, int]]

class IRunnerTransfer(Protocol):                                  # RunnerTransferStore, bound to source and destination
    def copy_runner_tables(
        self,
        *,
        workspace_ids: Mapping[str, str],
        bound_workspaces: Sequence[str],
        source: RunnerReadTransaction,
        transaction: RunnerTransaction,
    ) -> tuple[RowCopy, dict[str, str]]:
        """Copy the bound runner's rows of every runner-scoped table by reflection, in reference order, and carry its
        outbox rows; return the issued keys and the workspace map, seeded from bound_workspaces as today so a bound
        workspace with no runner rows still carries its host rows. Resolves source against its source store and
        transaction against its destination store."""

class IRunnerRowRemoval(Protocol):                                # RunnerRowRemovalStore
    def remove_runner_rows(self, *, keep_counters: bool, transaction: RunnerTransaction) -> None:
        """Delete the bound runner's rows from every runner-scoped table the store holds."""

class IReadCarriedHostRows(Protocol):                             # HostIngestStore over the source store
    def carried_host_rows(self, *, transaction: RunnerReadTransaction) -> CarriedHostRows:
        """Every host-scoped row the copy carries, by table, as today's merge_host_rows_locked reads them."""

class CarriedHostRows:
    """Opaque to the domain: built by carried_host_rows, consumed by merge_host_rows, as RowCopy is."""
```

```python
# transfer/moving.py — the domain composition                          engineering:transfer-two-units
with files.open_copy(source_url, destination_url, runner_id) as pair:
    src, dst = pair.source, pair.destination
    with src.units.read() as source, dst.units.begin() as locked:
        alongside = dst.names.named_runners(transaction=locked) if arrival is not None else ()
        copy, workspaces = pair.transfer.copy_runner_tables(
            workspace_ids=…, bound_workspaces=…, source=source, transaction=locked
        )
        rows = src.carried.carried_host_rows(transaction=source)
        dst.host_ingest.merge_host_rows(copy, rows, workspaces=workspaces, transaction=locked)
        if arrival is not None:
            dst.host_ingest.record_host_ingest(arrival.ingest, transaction=locked)
            dst.hosted.host([runner_id], arrival.hosting, alongside=alongside, transaction=locked)
            if arrival.hub_token is not None:
                dst.hub_tokens.seal_if_absent(runner_id, arrival.hub_token, at=arrival.ingest.ingested_at, transaction=locked)

with files.open(url, runner_id) as store, store.units.begin() as locked:
    store.removal.remove_runner_rows(keep_counters=…, transaction=locked)
    if drop_host:
        store.hub_tokens.drop(runner_id, transaction=locked)
        store.hosted.drop(runner_id, transaction=locked)
```

`open_copy` preserves the pair in `store/store_files.py:118–121` at `9b29215a1`. The source reader and the bulk
adapter's source side resolve the same token against the same engine. A token from reopening even the same URL on a
different engine is refused. Preserve `route_workspace` exclusions, workspace filtering and remapping, reference order,
batched host merges and conflict rollback (`runner_transfer_store.py:87–103`, `host_ingest_store.py:72–92`).

Neither unit takes a store lock (`decision:runner-transactions/one-daemon-per-database`): both run while the host is
stopped, and a removal from a source store behind head must not touch `store_locks`, which that store may lack.

## Flows

### Failure and replay

```text
copy_runner:   read(source) ─┬─ begin(destination) ─ copy tables ─ carry outbox ─ host rows and members ─ commit
                             │      raise anywhere before commit: destination rolls back, source untouched
ingest:        copy_runner ─ [ingest.after-copy.before-config] ─ config edit ─ [ingest.after-config.before-removal] ─ remove_runner_rows(source)
```

The ingest record lands in the destination unit with the rows it describes, so a restart at either crash point finds the
copy whole or absent and resumes as today. The removal is one unit on the source: a raise after any delete leaves the
source unchanged, as `tests/component/runner/transfer/test_transfer.py:399` pins today.
