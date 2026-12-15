---
name: transfer-and-removal
depends-on:
  - runner-unit-of-work
  - admission-and-retire
code:
  - blizzard/src/blizzard/runner/store/internal/runner_transfer_store.py::RunnerTransferStore.copy_runner
  - blizzard/src/blizzard/runner/store/internal/runner_transfer_store.py::RunnerRowRemovalStore.remove_runner_rows
  - blizzard/src/blizzard/runner/store/internal/row_transfer.py::TransferHandle
  - blizzard/src/blizzard/runner/store/internal/host_ingest_store.py::HostIngestStore.merge_host_rows_locked
  - blizzard/src/blizzard/runner/transfer/runner_stores.py::IRunnerBoundStores
external: github:paul-gross/blizzard#2751
---

# Transfer and removal

Opens the copy's two units and the removal's one in a domain composition over the offline openers, the bulk adapters
only taking tokens. Delivers `engineering:transfer-two-units`, `product:recovery-unchanged` for the copy and removal,
and the declared exceptions of `engineering:adapters-stay-apart`; shaped by
`decision:runner-transactions/transfer-composite` and `decision:runner-transactions/bulk-transfer-exception`. Spec
[transfer.md](../spec/transfer.md).

## Change

- `transfer/moving.py`'s `RunnerMove` implements `IRunnerBoundStores` over `IRunnerStoreFiles`, which
  `RunnerBoundStoreFiles` narrows to; `open_copy` binds the bulk adapter and both sets of participants to one engine per
  side. `RunnerMove` opens the offline `read()` on the source and `begin()` on the destination, calls
  `copy_runner_tables` with `bound_workspaces`, reads `carried_host_rows` from the source, and calls `merge_host_rows`,
  `record_host_ingest`, `host`, and `seal_if_absent` with the destination unit. `copy_runner` and `remove_runner_rows`
  keep their signatures.
- The removal opens one `begin()` and calls `remove_runner_rows`, then the hub token and hosting `drop`.
- `RowCopy` is declared in `transfer/rows.py`; `IRunnerTransferHandle`, `IRunnerRemovalHandle`, `TransferHandle`,
  `RemovalHandle`, `handle_of`, `removal_of`, and the transfer `*_locked` methods are removed. The hosted and hub-token
  helpers `_host_locked`, `_host_all_locked`, `_insert_hosted_locked`, `_hosts_any_locked`, `_append_fact_locked`,
  `seal_if_absent_locked`, and `_drop_locked` are renamed without the marker. Each bulk adapter keeps a comment naming
  it a declared exception.

## Acceptance

- A copy that raises after its last destination write leaves the destination unchanged (`blizzard:component-test`).
- The bulk copy and carried-host reader accept the same source token and reject one from a second engine over the same
  URL. Workspace remapping, batched merges and conflict rollback pass (`blizzard:component-test`, including
  `transfer/test_host_merge_reads.py`).
- A removal from a store at the runner store's floor revision succeeds and writes no `store_locks` row
  (`blizzard:component-test`).
- The removal rollback (`test_a_removal_that_fails_after_the_token_delete_leaves_every_row_in_place`) passes rewritten
  onto the composition and `drop`, asserting every row stays (`blizzard:component-test`).
- The full crash sweep passes, and the crash-point id guard passes unchanged (`blizzard:crash-sweep`,
  `blizzard:unit-test`). The ingest's two points are among them.
- An ingest between two stores written by the previous build completes (`blizzard:manual-runner-ingest`).
