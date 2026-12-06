---
name: epoch-fence
depends-on:
  - runner-unit-of-work
code:
  - blizzard/src/blizzard/runner/store/internal/takeover_store.py::TakeoverStore.locked_takeover
  - blizzard/src/blizzard/runner/store/internal/takeover_store.py::TakeoverStore.record_takeover
  - blizzard/src/blizzard/runner/store/internal/lease_record_store.py::LeaseRecordStore.record_mint
  - blizzard/src/blizzard/runner/lifecycle/takeover.py::TakeoverService.open
  - blizzard/src/blizzard/runner/lifecycle/spawn.py::Spawner._mint
  - blizzard/src/blizzard/runner/operator/requeue.py::RequeueService.requeue
---

# Epoch fence

Puts the takeover open, the lease mint, and the requeue mark under the runner lock, each reading what it decides on
inside its unit, so a takeover never shares an epoch with a lease the tick mints. Delivers `engineering:one-write-entry`
and `engineering:declared-locks` for the takeover family, the takeover, mint, and requeue rows of
`engineering:decisions-covered`, and the mint and takeover rows of `engineering:adapters-stay-apart`. Spec
[locks.md](../spec/locks.md#decisions-and-their-cover), [adapters.md](../spec/adapters.md#multi-concept-methods), and
[unit-of-work.md](../spec/unit-of-work.md#a-locked-decision).

## Change

- The takeover open declares `runner_lock(runner_id)`, then reads liveness, the active lease, the pending submission and
  requeue, the open takeover, and the latest epoch on the unit before it writes.
- The lease mint opens a unit declaring `runner_lock(runner_id)`, reads the latest epoch on it, and composes
  `record_mint` with `record_lease_token`; `record_takeover` likewise stops writing `lease_tokens`.
- `RequeueService.requeue` declares `runner_lock(runner_id)` and re-reads the open takeover and pending marks on the
  unit.
- `ITakeoverUnit`, `TakeoverUnit`, `takeover_unit_conn`, `TakeoverUnitMisuse`, and `locked_takeover` are removed.
  `lock_identity_row` stays for the brakes until `local-brakes`.

## Acceptance

- A takeover unit and a tick mint for one runner on two threads, the mint paused after its epoch read, never share an
  epoch (`blizzard:component-test`).
- A requeue racing a takeover open leaves no pending mark once the takeover is open (`blizzard:component-test`).
- The takeover race (`test_a_second_open_that_passed_admission_waits_for_the_first_and_is_refused`) passes rewritten
  onto `begin()` and `lock_set` (`blizzard:component-test`).
- `LeaseRecordStore` and `TakeoverStore` write no `lease_tokens` row (`blizzard:unit-test`).
- The full crash sweep passes, and the crash-point id guard passes unchanged (`blizzard:crash-sweep`,
  `blizzard:unit-test`). `takeover.after-open.before-kill` is reached after the unit commits.
- A runner host seeded by the last released build migrates onto this build, runs, and reports no invariant breach
  (`blizzard:rehearsal`).
