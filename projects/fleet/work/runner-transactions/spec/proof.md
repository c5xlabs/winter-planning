# Proof

The deterministic tests and the Postgres driver that prove the runner unit of work. Delivers
`engineering:postgres-locking-proof`, and the acceptance of `engineering:database-scoped-units`,
`engineering:declared-locks`, `engineering:sqlite-writer-lock-first`, `engineering:read-units`, and
`engineering:crash-points-preserved`. Test paths are under `blizzard/tests/`, measured on `master` at `a62906fbe`.

## Interfaces

### Component tests, SQLite, every pull request

`component/runner/store/test_transactions.py`, the runner twin of `component/hub/store/test_transactions.py`. Each case
asserts the raise and that no row was written.

| Case                                   | Setup                                                                                                          | Asserts                                                                                                                                                                            |
| -------------------------------------- | -------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Rollback across participants           | One unit: host settings write, two runners' settings writes, a lease's outbox row; the last participant raises | Every table as before the unit                                                                                                                                                     |
| Rollback across kinds                  | One unit: a runner-scoped write and a host-scoped write; the domain raises after both                          | Both absent                                                                                                                                                                        |
| Foreign token                          | A token object not minted by the runner store                                                                  | `TransactionMisuse`                                                                                                                                                                |
| Stale token                            | A token used after its block exits, committed and rolled back                                                  | `TransactionMisuse`                                                                                                                                                                |
| Cross-database token                   | A unit on store file A handed to a repository over file B                                                      | `TransactionMisuse`                                                                                                                                                                |
| Same database, other runner            | A unit opened by runner A's opener, joined by runner B's repository                                            | Commits; B's rows name B only                                                                                                                                                      |
| Superseded token                       | The unlocked token of a graduated unit                                                                         | `TransactionMisuse`                                                                                                                                                                |
| Graduation after a statement, or twice | A read, then `lock_set`; or two `lock_set`s                                                                    | `GraduationError`                                                                                                                                                                  |
| Coverage                               | A required-lock write with a unit locking another lease or runner, or none                                     | `TransactionMisuse`                                                                                                                                                                |
| Lease lock without a runner            | `lock_set(leases=[L])` on a unit from the unbound host opener                                                  | `TransactionMisuse`                                                                                                                                                                |
| Removal behind head                    | `remove_runner_rows(drop_host=True)` on a store at the runner store's floor revision, before `store_locks`     | Succeeds; the runner's rows, hub token, and hosting are gone                                                                                                                       |
| Lease of another runner                | `lock_set(leases=[L])` on runner A's opener, L a lease of runner B                                             | `TransactionMisuse`; no lock held                                                                                                                                                  |
| Offline unit                           | A unit from the offline opener; a write requiring any key; then `lock_set`                                     | The write commits with no `store_locks` row; `lock_set` raises `GraduationError`                                                                                                   |
| Read unit refused by a write           | `IRunnerReadUnits.read()` token to a write method                                                              | `TransactionMisuse`                                                                                                                                                                |
| One snapshot                           | A read unit; another thread commits between its two reads                                                      | Both reads see the state before the commit                                                                                                                                         |
| Read-then-write under contention       | Two threads, each `begin()`, read a row, write it, on WAL SQLite                                               | Both commit in turn; no `SQLITE_BUSY`; final value reflects both                                                                                                                   |
| Takeover vs. mint                      | A takeover unit and a tick mint for one runner on two threads, the mint paused after its epoch read            | The two epochs differ                                                                                                                                                              |
| First write, unique key                | Two threads write the first graph artifact, lease token, or workspace prompt for one key                       | Both succeed or one is refused typed; no `IntegrityError`                                                                                                                          |
| Required participation                 | Every method correct only under a lock                                                                         | Its `transaction` parameter has no default (signature check, as `test_the_admission_writes_require_a_unit`, `unit/runner/store/test_store.py:1557`, does for the lease unit today) |

For the first-write cases, SQLite's `BEGIN IMMEDIATE` prevents another writer from slipping in after a miss. Insert the
competing row on the same connection before the savepoint, then exercise the real constraint violation, retry and
commit. The nightly driver supplies the separate-connection race.

At `9b29215a1`, `component/runner/store/test_binding_recovery.py` and
`component/runner/lifecycle/test_binding_release.py` also cover the takeover unit. Keep their rollback, replay, scope
and replacement checks through both conversions. Seed an existing lease for the lease-only misuse test so it reaches the
participant. Race a worker ask with a recovery intent for that lease in both orders: the loser must observe the winner
under the runner key and write no conflicting fact.

Two kinds of existing test carry over. Behavior pins that call no removed API pass unchanged: the apply's refused
document and dry run (`component/runner/api/test_host_settings_apply.py:147,183`). Tests that drive or patch a removed
method are rewritten onto the domain opener and the plain methods, asserting the same outcome: the admission rollback
(`test_an_admission_that_fails_part_way_writes_nothing`, `component/runner/store/test_hosted_runner_store.py:100`, which
patches `seal_admitted_locked`), the removal rollback
(`test_a_removal_that_fails_after_the_token_delete_leaves_every_row_in_place`,
`component/runner/transfer/test_transfer.py:399`, which patches `drop_removed_locked`), the declaration race
(`test_an_admission_on_another_thread_waits_for_the_open_capture_unit_and_is_refused`,
`component/runner/test_declaration_admission_races.py:233`), the takeover race
(`test_a_second_open_that_passed_admission_waits_for_the_first_and_is_refused`,
`component/runner/lifecycle/test_takeover.py:364`), and the lease-unit misuse tests
(`unit/runner/store/test_store.py:1511-1557`), which move into the table above.

### Crash and replay

The crash sweep runs every registered runner crash point after each landing, and each point's recovery assertion is
unchanged (`engineering:crash-points-preserved`). A guard test pins the runner ids `discover_crash_points()` lists to a
committed list, so a landing that drops or renames a point fails it. Pin the full inventory at landing, including
`binding-recovery.after-intent`, `binding-recovery.after-hub-release`, `binding-recovery.after-binding-release`,
`release.binding-intent.before-hub` and `release.binding-after-release` (`lifecycle/binding_recovery.py:39–43` at
`9b29215a1`). Keep the intent commits before their crash points and the external calls outside the units. Extend the
list with any newly registered point; never regenerate it to hide a missing one. `blizzard dev check-invariants` runs on
a store written by a build from before the epic and then by the landing's build, seeded by `blizzard:rehearsal`, and
reports no breach of `runner:identity-row-hosted`, `runner:gapless-outbound-seq`,
`runner:gapless-transcript-outbound-seq`, or `runner:outbox-counter-above-seq`.

### Postgres driver, nightly

`scripts/check_runner_uow_postgres.py`, run beside `check_hub_uow_postgres.py` by
`.github/workflows/postgres-uow-concurrency.yml`, daily and on dispatch, never on a pull request or a `master` push. Use
one connection per thread against a migrated runner store. For two-writer exclusion cases hold the first unit open until
the second attempts acquisition; for first-insert races synchronize the misses before either insert.

| Case                             | First unit                                               | Second unit                                          | Asserts                                                                                                        |
| -------------------------------- | -------------------------------------------------------- | ---------------------------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| Lease lock excludes              | `lock_set(leases=[L])`, holds                            | `lock_set(leases=[L])`                               | Second waits until first commits                                                                               |
| Hosting lock excludes            | `hosting_lock()`, holds                                  | `hosting_lock()`                                     | Second waits until first commits                                                                               |
| Runner settings compare-and-set  | Change a key under `runner_lock(R)` with `if_match=N`    | Change it differently with the same key and revision | One commit at N+1, one `SettingsRevisionConflict`; only the winner's entries and one matching history row land |
| Absent-resource lock excludes    | `runner_lock(R)`, R with no identity row                 | `runner_lock(R)`                                     | Second waits; exactly one `store_locks` row for R                                                              |
| First host settings write        | `host_settings_lock()`, no `host_settings` row           | the same                                             | Second waits; one `host_settings` row at revision 1 then 2                                                     |
| Empty host record kind           | `host_records_lock(WORKSPACE)`, no rows                  | the same                                             | Second waits                                                                                                   |
| Host record create race          | create record K of an empty kind                         | create K                                             | One record; the second refused `RecordExists`                                                                  |
| Different keys run together      | `runner_lock(A)`                                         | `runner_lock(B)`                                     | Second does not wait                                                                                           |
| Overlapping sets, declared order | `lock_set(keys=[host_settings, runner A, runner B])`     | `lock_set(keys=[runner B, host_settings])`           | No deadlock; both commit                                                                                       |
| Declaration vs. capture          | capture under `leases=[L]`                               | `record_attachment` under `leases=[L]`               | The attachment is refused `AttachmentTooLate` or lands before the capture's read, never after it               |
| Graph artifact first write       | insert a graph's first artifact row                      | the same row                                         | Both succeed; one row                                                                                          |
| Lease token re-mint              | update-else-insert the lease's token                     | the same lease, another token                        | Both succeed; one row, the last writer's token                                                                 |
| Workspace prompt first set       | set a workspace's prompt                                 | the same workspace                                   | Both succeed; one row                                                                                          |
| Counter allocation               | 8 threads enqueue outbox rows for one runner             | —                                                    | Seqs gapless and unique; counter at the max                                                                    |
| Fact counter, first allocation   | 8 threads write the first sequenced fact of a new runner | —                                                    | One counter row; seqs gapless                                                                                  |

In a separate settings run raise after the history append and verify that entries, revision and history roll back
together. Remove only the claims directly proven from `verification/blizzard/gaps.md`'s "The runner store under
Postgres" and "Runner settings under Postgres" entries, and the driver is declared as
`blizzard:postgres-runner-uow-concurrency` in the verification matrix.
