---
name: lease-unit
depends-on:
  - runner-unit-of-work
code:
  - blizzard/src/blizzard/runner/store/internal/lease_lock_store.py::LeaseLockStore.locked
  - blizzard/src/blizzard/runner/store/internal/base.py::LeaseUnit
  - blizzard/src/blizzard/runner/lifecycle/judgement/judgement.py::Judgement
  - blizzard/src/blizzard/runner/lifecycle/judgement/git_commit_declaration.py::GitCommitDeclarationService
  - blizzard/src/blizzard/runner/operator/attachments.py::AttachmentService
---

# Lease unit

Moves the declaration admission and the outcome capture from the lease unit onto `begin()` with a declared lease lock.
Delivers `engineering:one-write-entry` and `engineering:declared-locks` for the lease family, and
`engineering:announce-after-commit`. Spec [handles.md](../spec/handles.md#members-folded-into-plain-methods) and
[locks.md](../spec/locks.md#decisions-and-their-cover).

## Change

- The capture, the git commit declaration, and the attachment open the runner opener's `begin()` and declare
  `lock_set(leases=[lease_id])`.
- Every `unit: ILeaseUnit` keyword becomes `transaction`: a required `LockedRunnerTransaction` where the write needs the
  lease, resolved with `connection_for(…, lease=)`, and an optional read or write token elsewhere.
- `ILeaseUnit`, `LeaseUnit`, `unit_conn`, `LeaseUnitMisuse`, `IWriteLeaseLock`, and `LeaseLockStore` are removed.
- The capture still announces its outbound facts after the unit commits.

## Acceptance

- The declaration race (`test_an_admission_on_another_thread_waits_for_the_open_capture_unit_and_is_refused`) passes
  rewritten onto `begin()` and `lock_set`, and the lease-unit misuse tests move into the runner transactions tests
  ([proof.md](../spec/proof.md#component-tests-sqlite-every-pull-request)) (`blizzard:component-test`).
- An attachment or declaration write given a unit that locked another lease, or none, raises `TransactionMisuse`, and
  its `transaction` parameter has no default (`blizzard:unit-test`).
- No runner store adapter takes a publisher (`blizzard:unit-test`).
- The full crash sweep passes, and the crash-point id guard passes unchanged (`blizzard:crash-sweep`,
  `blizzard:unit-test`).
