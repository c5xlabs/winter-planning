---
name: admission-and-retire
depends-on:
  - runner-unit-of-work
code:
  - blizzard/src/blizzard/runner/store/internal/runner_admission_store.py::RunnerAdmissionStore
  - blizzard/src/blizzard/runner/store/internal/admission_handle.py::AdmissionHandle
  - blizzard/src/blizzard/runner/hosting/service.py::HostedRunnerService
  - blizzard/src/blizzard/runner/store/internal/host_hosted_runner_store.py::HostHostedRunnerStore
external: github:paul-gross/blizzard#2750
---

# Admission and retire

Opens the admission, the join, the add, and the retire's fact append in the domain under the hosting lock, removing the
admission handle and its adapter. Delivers `engineering:one-write-entry` and `engineering:database-scoped-units` for the
admission family and the admission and retire rows of `engineering:decisions-covered`. Spec
[handles.md](../spec/handles.md#the-admission-in-target-form),
[adapters.md](../spec/adapters.md#handle-composed-writes), and [locks.md](../spec/locks.md#decisions-and-their-cover).

## Change

- `HostedRunnerService._add` opens the host opener's `begin()`, declares `hosting_lock()` and the admitted runner's
  `runner_lock`, reads `named_runners` on the unit, and calls the identity, settings, hosting, and hub-token
  repositories; a domain join opener replaces the CLI's `record_joined`. `host` requires a `LockedRunnerTransaction`,
  and `HostFileRunners.host` opens the host opener's unit declaring `hosting_lock()`, passing `alongside=()`
  ([handles.md](../spec/handles.md#standalone-locked-writes)).
- The operator retire's fact append and `HubNoticedRetirement.record_retired` each declare `hosting_lock()`, re-read the
  retired state on the unit, and append none when retired; the operator's hub call stays before the unit.
- The four `*_admitted_locked` methods fold into their plain twins; `RunnerAdmissionStore`, `IRunnerAdmission`,
  `IAdmissionHandle`, `AdmissionHandle`, and `admission_of` are removed. `HostedRunnerService._adding` stays in process
  (`decision:runner-transactions/in-process-exclusions`).

## Acceptance

- The admission rollback (`test_an_admission_that_fails_part_way_writes_nothing`) passes rewritten onto the domain
  opener and the plain methods, asserting that nothing is written (`blizzard:component-test`).
- An operator retire and a hub-noticed retirement of one runner on two threads append one retired fact
  (`blizzard:component-test`).
- The full crash sweep passes, and the crash-point id guard passes unchanged (`blizzard:crash-sweep`,
  `blizzard:unit-test`). `hostrunner.add.after-rows.before-start` is reached after the unit commits.
- A runner host seeded by the last released build migrates onto this build, runs, and reports no invariant breach
  (`blizzard:rehearsal`).
