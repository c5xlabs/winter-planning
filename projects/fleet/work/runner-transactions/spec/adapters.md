# Adapters stay apart

Which runner store adapters write another area's tables, and how each write moves to the domain. Delivers
`engineering:adapters-stay-apart`. Paths are under `blizzard/src/blizzard/runner/`, store adapters under
`store/internal/`, measured on `master` at `a62906fbe`.

An adapter writes only its own area's tables. A write spanning areas is composed by the domain, which opens one unit
through `IRunnerTransactions.begin` and calls each repository with it ([unit-of-work.md](./unit-of-work.md)). Reading
another area's rows, or a subquery over them inside one's own statement, is not a cross-area write. The lease adapters
(`LeaseRecordStore`, `LeaseSessionStore`, `LeaseLivenessStore`) are one area and share `leases`.

## Domain

### Multi-concept methods

| Method                                                                          | Other area's tables it writes                                                                                                                                     | Domain caller                                             | Target composition, one unit                                                                                                                             |
| ------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `LeaseRecordStore.record_mint` (`lease_record_store.py:261`)                    | `lease_tokens` (tokens: `TokenStore.record_lease_token`, `token_store.py:55`)                                                                                     | `lifecycle/spawn.py:828`                                  | `record_mint` (lease, context, harness, `lease.minted` outbox row) + `record_lease_token`                                                                |
| `LeaseRecordStore.record_closure` (`:322`)                                      | `transcript_segments`, `transcript_outbound_buffer` (transcripts: `finalize_transcript_segment`, `transcript_ledger_store.py:339`)                                | `lifecycle/attempt.py:669`                                | `record_closure` (closure, its outbox facts) + `finalize_transcript_segment` per open segment of the lease, read in the unit                             |
| `LeaseLivenessStore.record_spawn` (`lease_liveness_store.py:406`)               | `transcript_segments`, `transcript_outbound_buffer` (`_open_transcript_segment`, `:83`); `park_resumes` (asks: `AskStore.record_park_resume`, `ask_store.py:159`) | `lifecycle/dormant.py:839`                                | `record_spawn` (lease pid, spawn, outbox row) + `open_transcript_segment` (`transcript_ledger_store.py:292`) + `record_park_resume` when resuming a park |
| `LeaseLivenessStore.record_identified_spawn` (`:531`)                           | `transcript_segments`, `transcript_outbound_buffer` (`:553`)                                                                                                      | `lifecycle/spawn.py:560`                                  | `record_identified_spawn` + `open_transcript_segment`                                                                                                    |
| `TakeoverStore.record_takeover` (`takeover_store.py:105`)                       | `lease_tokens` (`:150-155`)                                                                                                                                       | `lifecycle/takeover.py:643`                               | `record_takeover` (takeover, `lease.minted` fence row, entry) + `record_lease_token`                                                                     |
| `ServedProjectsStore.record_served_projects` (`projects_answer_store.py:49`)    | `runner_identity.projects_answered_at` (identity: `RunnerIdentityStore`)                                                                                          | `lifecycle/registration.py:210`                           | `record_served_projects` + `record_projects_answered(at, *, transaction=)`, new on `IRunnerIdentityStore`                                                |
| `HostLaneStore.record_host_external_usage_attempt` (`host_lane_store.py:28`)    | `external_usage_samples` (external usage: `ExternalUsageStore`)                                                                                                   | `usage/external_usage_sample.py:171`                      | `ExternalUsageStore.record_attempt_sample` + `HostLaneStore.enqueue_host_report`, both host stores                                                       |
| `OutboundStore.enqueue_outbound`, completion path (`outbound_store.py:136-141`) | `shell_attempt_events` `submitted` (leases)                                                                                                                       | `OutboundFacts.completion` (`hub/outbound.py`)            | the completion's outbox row + `IWriteLeaseRecordRepository.record_shell_submitted`, only while the lease's attempt is `waiting`                          |
| `OutboundStore.ack_shell_mint` (`outbound_store.py:147-161`)                    | `shell_attempt_events` disposition (leases)                                                                                                                       | `OutboundDrain`, shell-mint branch (`lifecycle/drain.py`) | `ack_shell_mint(…, transaction=)`, answering whether it acked + `record_shell_disposition` only when it did                                              |

`_open_transcript_segment` closes a lease's prior open segment and enqueues its final row before opening the next
(`lease_liveness_store.py:83-128`); `TranscriptLedgerStore.open_transcript_segment` takes over that behavior so the
three spawn paths and the ledger share one implementation. A lease adapter keeps reading the ledger's rows where a
decision needs them, through the ledger's read port joining the unit.

Each composition runs inside the unit the caller opens today implicitly through the method's own `begin()`, so every row
the old method committed together still commits together (`engineering:crash-points-preserved`).

### Handle-composed writes

The admission and the settings apply are adapters today only because the members needed one connection. Each opener
moves to the domain, which opens the unit and calls the same members, now plain repository methods taking `transaction`
([handles.md](./handles.md)):

| Adapter removed                                              | Domain opener taking its place                                                                                                                      |
| ------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| `RunnerAdmissionStore` (`runner_admission_store.py:34`)      | `HostedRunnerService._add` (`hosting/service.py:139`), and a domain join opener the CLI's `record_joined` (`cli/runtime.py:602`) calls in its place |
| `HostSettingsApplyStore` (`host_settings_apply_store.py:49`) | `HostSettingsApplication.apply` / `.export` (`settings/authoring.py:132,150`)                                                                       |

### Shared helpers

`base.py`'s sequence seam stays shared (`decision:runner-transactions/shared-sequence-seam`):

```python
# store/internal/base.py — called by an adapter on the connection connection_for or connection_in gave it
def insert_outbox_rows(store, conn, table, rows) -> list[int]: ...   # outbound_buffer, transcript_outbound_buffer
def insert_outbox_row(store, conn, table, **row) -> int: ...
def insert_fact_row(store, conn, table, **row) -> int: ...           # env_bindings, binding_releases, pause_parks,
                                                                    # pause_park_resumes, requeues, leases
def enqueue_transcript_final(store, conn, segment, *, at) -> None: ...
def carry_outbox_rows(source_store, source, destination_store, destination) -> None: ...
```

`lease_tokens` belongs to the tokens area: `replace_lease_token` lives in `token_store.py`, its only caller, and
`replace_keyed_row` stays in `base.py` as a shared helper taking its `table`. `host_settings_store`,
`host_settings_record`, `host_record_store`, and `host_record_rows` form one area, `host_settings`: they share the
`host_setting_changes` log, and the settings apply writes them together.

An adapter writing its own fact and its outbound row through the seam writes no other area's table: the outbox and
counters belong to the seam, not to `OutboundStore`. `OutboundStore` keeps the queue's reads, acks, and prunes.

### Declared exceptions

`RunnerTransferStore.copy_runner_tables` and `RunnerRowRemovalStore.remove_runner_rows` write every runner-scoped table
by reflection (`decision:runner-transactions/bulk-transfer-exception`). `HostIngestStore.merge_host_rows`, with the
private writers it reaches, is the copy's host half: it writes other host areas' tables by each table's declared
`transfer` treatment, and is part of the same declared exception. Neither opens a unit or calls another adapter: the
domain composition in `transfer/moving.py` opens the units and calls the host members ([transfer.md](./transfer.md)).
Each keeps a comment naming it a declared exception of `engineering:adapters-stay-apart`.

### Cross-kind writes

`bzh:host-stores-confined` admits four cross-kind writes today: the external-usage attempt, the transfer copy and
removal, the admission, and the settings apply. Once the admission and the settings apply are opened by the domain,
three remain:

- `ExternalUsageStore.record_external_usage_attempt` (`host_external_usage_store.py:192`), a host store writing its own
  sample and the runner's outbound report through the seam; not a cross-area write under this file's test, so no
  exception of `engineering:adapters-stay-apart`.
- The transfer copy and the removal, above.

`HostLockStore` (`host_lock_store.py`, [locks.md](./locks.md)) is a host member writing only the host-scoped
`store_locks`, so it adds none.
