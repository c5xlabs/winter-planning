# Handles and units

Every type the runner passes between repositories to share a transaction, every member that takes one, and what each
folds into. Delivers `engineering:one-write-entry` and `engineering:read-units`. Paths are under
`blizzard/src/blizzard/runner/`, store adapters under `store/internal/`, measured on `master` at `a62906fbe`.

## Domain

### The seven families

| Family         | Protocol                                        | Concrete, recovery                                                   | Checks                         | Opener, first statement                                                                                                                      |
| -------------- | ----------------------------------------------- | -------------------------------------------------------------------- | ------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------- |
| Admission      | `IAdmissionHandle` (`hosting/ports.py:81`)      | `AdmissionHandle`, `admission_of` cast (`admission_handle.py:14,20`) | none                           | `RunnerAdmissionStore.admit` / `record_joined` (`runner_admission_store.py:57,68`); the identity upsert, no lock                             |
| Settings apply | `IApplyHandle` (`settings/ports.py:213`)        | `ApplyHandle`, `apply_of` cast (`apply_handle.py:14,19`)             | none                           | `HostSettingsApplyStore.apply` (`host_settings_apply_store.py:67`); no-op `UPDATE host_settings`. `held()` (`:132`) wraps a read transaction |
| Transfer       | `IRunnerTransferHandle` (`transfer/rows.py:69`) | `TransferHandle`, `handle_of` cast (`row_transfer.py:22,46`)         | none                           | `RunnerTransferStore.copy_runner` (`runner_transfer_store.py:75`); source and destination `begin()` on two engines, no lock                  |
| Removal        | `IRunnerRemovalHandle` (`transfer/rows.py:79`)  | `RemovalHandle`, `removal_of` cast (`row_transfer.py:33,41`)         | none                           | `RunnerRowRemovalStore.remove_runner_rows` (`runner_transfer_store.py:159`); a table-name read, no lock                                      |
| Pause brakes   | `ILockedBrakes` (`throttle/pause.py:259`)       | `_LockedBrakes`, `_conn_of` cast (`pause_store.py:36,45`)            | none                           | `PauseStore.locked_brakes` (`pause_store.py:181`); no-op `UPDATE runner_identity`                                                            |
| Lease unit     | `ILeaseUnit` (`leases/lease_lock.py:22`)        | `LeaseUnit`, `unit_conn` (`base.py:51,62`)                           | liveness, minting store, lease | `LeaseLockStore.locked` (`lease_lock_store.py:20`); no-op `UPDATE leases`                                                                    |
| Takeover unit  | `ITakeoverUnit` (`lifecycle/takeover.py:260`)   | `TakeoverUnit`, `takeover_unit_conn` (`base.py:75,85`)               | liveness, minting store        | `TakeoverStore.locked_takeover` (`takeover_store.py:59`); no-op `UPDATE runner_identity`                                                     |

Each family becomes `IRunnerTransactions.begin` (or `IRunnerReadUnits.read`) opened by the domain, one `lock_set`, and
plain repository methods taking `transaction` ([unit-of-work.md](./unit-of-work.md)). The lock each declares is in
[locks.md](./locks.md).

## Interfaces

### Members folded into plain methods

| Removed                                                                                                                                                                        | Adapter                                                                                                              | Replaced by                                                                                                                                                                                                                    |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `IWriteAdmittedIdentity.record_admitted_locked` (`hosting/ports.py:94`)                                                                                                        | `identity_store.py:62`                                                                                               | `record_runner_identity(identity, *, transaction=None)` (`identity_store.py:51`)                                                                                                                                               |
| `IWriteAdmittedSettings.create_admitted_locked` (`hosting/ports.py:102`)                                                                                                       | `settings_store.py:69`                                                                                               | `create_admitted(admission, *, transaction: LockedRunnerTransaction)`                                                                                                                                                          |
| `IWriteAdmittedHosting.host_admitted_locked` (`hosting/ports.py:110`)                                                                                                          | `host_hosted_runner_store.py:93`                                                                                     | `host(runner_ids, hosting, *, alongside, transaction: LockedRunnerTransaction)`, today's `host` (`:86`) gaining both keywords; covered by `hosting_lock()`                                                                     |
| `IWriteAdmittedHubToken.seal_admitted_locked` (`hosting/ports.py:120`)                                                                                                         | `host_hub_token_store.py:122`                                                                                        | `seal_if_absent(runner_id, token, *, at, transaction=None)` (`:67`); joined, it inserts through `create_in_unit`, so a lost first insert leaves the unit usable on Postgres                                                    |
| `IApplySettingsRecord.lock_locked` (`settings/ports.py:220`), `IApplyHostRecords.lock_locked` (`:244`)                                                                         | `host_settings_store.py:78`, `settings_store.py:88`, `host_record_store.py:51`                                       | The unit's `lock_set` ([locks.md](./locks.md))                                                                                                                                                                                 |
| `IApplySettingsRecord.snapshot_locked` (`settings/ports.py:222`), `IApplyHostRecords.records_locked` (`:246`)                                                                  | `host_settings_store.py:82`, `settings_store.py:84`, `host_record_store.py:55`                                       | `snapshot(*, transaction: RunnerReadTransaction \| None = None)`, `records(*, transaction=…)`                                                                                                                                  |
| `IApplySettingsRecord.write_locked` (`settings/ports.py:224`), `IApplyHostRecords.apply_locked` (`:250`)                                                                       | `host_settings_store.py:86`, `settings_store.py:92`, `host_record_store.py:58`                                       | `write(change, …, *, transaction: LockedRunnerTransaction)`, `apply(write, actor, *, transaction: LockedRunnerTransaction)`; each standalone caller opens its own unit ([Standalone locked writes](#standalone-locked-writes)) |
| `IWriteHostIngestRepository.merge_host_rows_locked` (`transfer/rows.py:99`)                                                                                                    | `host_ingest_store.py:71`                                                                                            | `merge_host_rows(copy: RowCopy, rows: CarriedHostRows, *, workspaces, transaction: RunnerTransaction)`, the rows read from the source by `carried_host_rows` ([transfer.md](./transfer.md))                                    |
| `IWriteHostIngestRepository.record_host_ingest_locked` (`transfer/rows.py:105`)                                                                                                | `host_ingest_store.py:89`                                                                                            | `record_host_ingest(ingest, *, transaction: RunnerTransaction)`                                                                                                                                                                |
| `IWriteCarriedHosting.host_carried_locked` (`transfer/rows.py:113`)                                                                                                            | `host_hosted_runner_store.py:97`                                                                                     | `host(runner_ids, hosting, *, alongside, transaction=…)`, given the offline unit ([locks.md](./locks.md#offline-units))                                                                                                        |
| `IWriteCarriedHubTokenRepository.seal_carried_locked` (`transfer/rows.py:124`)                                                                                                 | `host_hub_token_store.py:116`                                                                                        | `seal_if_absent(runner_id, token, *, at, transaction=…)`                                                                                                                                                                       |
| `IWriteRemovedHubTokenRepository.drop_removed_locked` (`transfer/rows.py:133`)                                                                                                 | `host_hub_token_store.py:133`                                                                                        | `drop(runner_id, *, transaction=None)` (`:127`), keeping the table-exists guard                                                                                                                                                |
| `IWriteRemovedHostingRepository.drop_removed_locked` (`transfer/rows.py:142`)                                                                                                  | `host_hosted_runner_store.py:117`                                                                                    | `drop(runner_id, *, transaction=None)`, keeping the table-exists guard                                                                                                                                                         |
| `local_brake_locked` (`throttle/pause.py:314`)                                                                                                                                 | `pause_store.py:186`                                                                                                 | `local_brake(*, transaction: RunnerReadTransaction \| None = None)`                                                                                                                                                            |
| `record_local_pause_locked` (`throttle/pause.py:320`)                                                                                                                          | `pause_store.py:200`                                                                                                 | `record_local_pause(…, *, transaction: LockedRunnerTransaction)` (`:119`)                                                                                                                                                      |
| `IWriteLeaseLock.locked` (`leases/lease_lock.py:27`)                                                                                                                           | `lease_lock_store.py:20`                                                                                             | `begin()` + `lock_set(leases=[lease_id])`                                                                                                                                                                                      |
| `IWriteTakeoverRepository.locked_takeover` (`lifecycle/takeover.py:268`)                                                                                                       | `takeover_store.py:59`                                                                                               | `begin()` + `lock_set(keys=[runner_lock(runner_id)])`                                                                                                                                                                          |
| `unit: ILeaseUnit` on `record_attachment`, `record_git_commit_declaration`, `current_under`                                                                                    | `attachment_store.py:46`, `git_commit_declaration_store.py:99`                                                       | `transaction: LockedRunnerTransaction`, resolved with `connection_for(…, lease=)`                                                                                                                                              |
| `unit: ILeaseUnit \| None` on `attachments_for_lease`, `git_commit_declarations_for_lease`, `submission_buffered`, `enqueue_outbound`, `OutboundFacts.completion` / `decision` | `attachment_store.py:26`, `git_commit_declaration_store.py:29`, `outbound_store.py:40,98`, `hub/outbound.py:103,110` | `transaction: RunnerReadTransaction \| None` for reads, `RunnerTransaction \| None` for writes                                                                                                                                 |
| `unit: ITakeoverUnit` on `record_takeover`; `ITakeoverUnit \| None` on `open_takeover_for_chunk`                                                                               | `takeover_store.py:105,67`                                                                                           | `transaction: LockedRunnerTransaction`; `RunnerReadTransaction \| None`                                                                                                                                                        |

A twin whose plain method already exists folds into it; the private `*_locked(conn, …)` helpers that twins share
(`seal_if_absent_locked`, `_write_locked`, `_hosts_any_locked`, `_host_all_locked`, `_host_locked`,
`_insert_hosted_locked`, `_drop_locked`, `_append_fact_locked`) are renamed without the marker in the change that
converts their callers.

### Binding recovery participants

At `9b29215a1`, `IRecoveryUnit` (`environments/recovery.py`) is a participant in the existing families, not another
opener. `base.py:96–103` accepts either old unit, but all production callers in `lifecycle/binding_recovery.py` use
`locked_takeover`. When the lease unit goes, narrow `recovery_unit_conn` to checked takeover units only; reject a
foreign or lease-only token with `TransactionMisuse`. When the takeover unit goes, remove the bridge altogether.

`identified_held_bindings` takes an optional read transaction. `record_binding_release` and `record_binding_recovery`
require a `LockedRunnerTransaction` covering the bound runner. `complete_binding_release` joins that same locked
transaction for the guarded completion; standalone completions retain their conditional updates and short writes.
`binding_recovery_pending`, `takeover_scope_current`, `recovery_lease_ask_clear`, and `lease_less_release_allowed` take
the caller's locked runner transaction. The decisions and their competing writers are in
[locks.md](./locks.md#decisions-and-their-cover).

### Types removed

`IAdmissionHandle`, `AdmissionHandle`, `admission_of`, `IApplyHandle`, `ApplyHandle`, `apply_of`,
`IRunnerTransferHandle`, `IRunnerRemovalHandle`, `TransferHandle`'s handle role, `RemovalHandle`, `handle_of`,
`removal_of`, `ILockedBrakes`, `_LockedBrakes`, `_conn_of`, `ILeaseUnit`, `IWriteLeaseLock`, `LeaseUnit`, `unit_conn`,
`LeaseUnitMisuse`, `ITakeoverUnit`, `TakeoverUnit`, `takeover_unit_conn`, `TakeoverUnitMisuse`, `IRecoveryUnit`,
`recovery_unit_conn`, `lock_identity_row`, `LeaseLockStore`, `RunnerAdmissionStore`, `HostSettingsApplyStore`,
`IRunnerAdmission`, `IApplyHostSettings`.

`TransferHandle`'s `issued` map (source key to destination key, per table) is copy state, not a transaction: it becomes
`RowCopy`, declared in `transfer/rows.py`, which the bulk copy returns and the domain hands to `merge_host_rows`, whose
appended host rows remap their references through it and record the keys they are issued
(`host_ingest_store.py:116-130`) ([transfer.md](./transfer.md)).

### Standalone locked writes

A write that requires a `LockedRunnerTransaction` has no unlocked form. Each caller that calls it alone today opens the
unit and declares the key in its place:

| Write                                                                                                                                    | Standalone callers                                                                                                                                                                 | Declares                  |
| ---------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------- |
| Runner settings `write`, `seed`                                                                                                          | `RunnerSettingsAuthoring` (`settings/authoring.py:51`), `RunnerSettingsSeed` (`settings/seed.py:31`)                                                                               | `runner_lock(runner_id)`  |
| Host settings `write`, `seed`                                                                                                            | `HostSettingsAuthoring` (`settings/authoring.py:92`); the host seed at start (`cli/runtime.py:1126`)                                                                               | `host_settings_lock()`    |
| Host record `apply`                                                                                                                      | `HostRecordService` (`host_records/service.py:84,94`), reached by the API, `cli/host_records.py`, and the record seed                                                              | `host_records_lock(kind)` |
| `record_local_pause`                                                                                                                     | `throttle/pause.py` (`set_local_pause`, `engage`)                                                                                                                                  | `runner_lock(runner_id)`  |
| `host` with `alongside`                                                                                                                  | the admission and join ([The admission](#the-admission-in-target-form)); the transfer copy, on the offline unit                                                                    | `hosting_lock()`          |
| `host` without `alongside`                                                                                                               | `HostFileRunners.host` (`host_file_runners.py:29`), at start (`cli/runtime.py:1153`) and from `cli/runners_stopped.py:94,136` and `cli/tick_stopped.py:129`; passes `alongside=()` | `hosting_lock()`          |
| `record_retired(runner_id, hosting, *, transaction: LockedRunnerTransaction)`, `append_fact(…, *, transaction: LockedRunnerTransaction)` | `HubNoticedRetirement.record_retired` (`hosting/retirement.py:42`), `HostedRunnerService.retire` (`hosting/service.py:172`)                                                        | `hosting_lock()`          |

At `9b29215a1` the host settings seed caller is `HostSettingsSeeder.seed` (`host_seeding.py:72`), and the runner seed
calls the store in `settings/seed.py:57`. Both keep `SettingsWrites` validation, revision and history behavior on the
unit's connection (`settings/writes.py`).

A stopped-host CLI path that calls one of these (`cli/host_records_stopped.py`, `cli/runners_stopped.py`,
`cli/tick_stopped.py`, the join) reaches it through the same domain service, over the ordinary host opener: its store is
already judged current (`store_write_guard`, `judged_store`), so the declared keys are taken as in the daemon. Only the
transfer copy and removal use the offline opener ([locks.md](./locks.md#offline-units)).

## Flows

### The settings apply, in target form

```python
# settings/authoring.py — HostSettingsApplication.apply                      engineering:one-write-entry
with self._transactions.begin() as transaction:
    locked = transaction.lock_set(keys=[
        host_settings_lock(), host_records_lock(WORKSPACE), host_records_lock(SUBSCRIPTION),
        *(runner_lock(runner_id) for runner_id in stated),
    ])
    held = HeldHostState(
        host=self._host.snapshot(transaction=locked),
        runners=tuple(HeldRunner(r, self._runners.of(r).snapshot(transaction=locked)) for r in stated),
        workspaces=self._workspaces.records(transaction=locked),
        subscriptions=self._subscriptions.records(transaction=locked),
    )
    prepared = self._prepare(document, held)                      # domain judgment, inside the unit, as today
    ...                                                           # host, record, and runner writes, transaction=locked
    if dry_run:
        raise _DryRun(prepared.plan)                              # rolls the unit back; caught outside the with
```

`export` opens `IRunnerReadUnits.read()` and takes the same four reads, with no lock and no write handle.

### The admission, in target form

```python
# hosting/service.py — HostedRunnerService._add, after the hub mints runner_id      engineering:one-write-entry
admitted = self._admitted.of(runner_id)            # identity and settings repositories bound to the new runner
with self._transactions.begin() as transaction:    # the host opener
    locked = transaction.lock_set(keys=[hosting_lock(), runner_lock(runner_id)])
    named = self._audit.named_runners(transaction=locked)   # under hosting_lock(), so no concurrent add moves it
    admitted.identity.record_runner_identity(identity, transaction=locked)
    admitted.settings.create_admitted(admission, transaction=locked)
    self._hosted.host([runner_id], admission.hosting(), alongside=named, transaction=locked)
    self._hub_tokens.seal_if_absent(runner_id, token, at=admission.at, transaction=locked)
# crash point hostrunner.add.after-rows.before-start is reached after this block, as today
```
