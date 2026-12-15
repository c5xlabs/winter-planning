# Gates and rules

The rule edits and mechanical gates that hold the runner to the unit of work once every family is converted. Delivers
`engineering:final-form-rules`. Paths are under `blizzard/`, rules under blizzard-context's `architecture/`.

## Interfaces

### Rules

| Rule                               | Final form                                                                                                                                                                                               |
| ---------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `bzh:unit-of-work`                 | Names the runner store in scope beside the hub, citing `IRunnerTransactions` and `IRunnerReadUnits`                                                                                                      |
| `bzh:transaction-participation`    | Drops the clause naming the runner store outside it                                                                                                                                                      |
| `bzh:transaction-graduation`       | Names `RunnerTransaction.lock_set` beside the hub's                                                                                                                                                      |
| `bzh:store-exclusive-write`        | Names the runner's declared locks, and admits an in-process exclusion only for work outside the store, sound because one daemon owns the database (`decision:runner-transactions/in-process-exclusions`) |
| `bzh:sibling-adapter-independence` | Names the runner's adapters in scope, with the bulk copy and removal as its declared exceptions                                                                                                          |
| `bzh:host-stores-confined`         | Admits three cross-kind writes: the external-usage attempt, the transfer copy, and the removal ([adapters.md](./adapters.md#cross-kind-writes))                                                          |

### Gates

Guard tests in `tests/guards/test_layering.py`, run in the unit tier.
`test_runner_store_adapters_do_not_import_one_another` already fails on an adapter importing another; three are added:

| Gate                                           | Scans                                                                 | Fails on                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| ---------------------------------------------- | --------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `test_runner_has_no_handle_or_locked_twin`     | every module under `src/blizzard/runner/`                             | any type [handles.md](./handles.md#types-removed) removes, or a function or method named `*_locked` under `src/blizzard/runner/store/` or on a repository Protocol. The harness's process handles and `HostRoot._attach_locked`, a thread-lock helper, are not matched                                                                                                                                                                                                                             |
| `test_runner_adapters_write_their_own_tables`  | every module under `src/blizzard/runner/store/internal/`              | an `insert`, `update`, or `delete` of a table whose `info["owner"]` differs from the module's `AREA`, outside `base.py`'s seam inserts, `transactions.py`'s `lock_leases`, and the declared bulk exceptions: `RunnerTransferStore.copy_runner_tables`, `RunnerRowRemovalStore.remove_runner_rows`, and `HostIngestStore.merge_host_rows` with the private writers it reaches. A write whose table the scan cannot resolve fails unless admitted, and an admitted entry that no longer writes fails |
| `test_runner_adapters_take_no_repository_port` | every adapter constructor under `src/blizzard/runner/store/internal/` | a parameter annotated with a `Protocol` declared under `src/blizzard/runner/`; `transactions.py`'s unit openers are the unit seam, not adapters, and are not scanned                                                                                                                                                                                                                                                                                                                               |

```python
# runner/store/schema.py — each table gains its owning area beside scope and transfer   engineering:adapters-stay-apart
lease_tokens = Table("lease_tokens", metadata, ..., info={"scope": "runner", "owner": "tokens"})
```

Each adapter module declares its area as a module constant `AREA`; the area names follow [adapters.md](./adapters.md),
and the lease adapters share `lease`. An outbox table is owned by the adapter that acks and prunes it (`outbound_buffer`
by `OutboundStore`, `transcript_outbound_buffer` by `TranscriptLedgerStore`, `host_outbound_buffer` by `HostLaneStore`),
and a counter table by `seam`; every other adapter reaches them only through `base.py`'s seam. `store_locks` is owned by
`HostLockStore`'s area, `locks`. Each gate is proven on a planted breach, as the hub's guards are.

The store's connection resolver for a runner-locked decision is `connection_for_runner`, beside `connection_for`, in
`store/internal/transactions.py`; it carries no `*_locked` marker, so the handle gate needs no special case for it.
