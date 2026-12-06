---
name: postgres-proof
depends-on:
  - unique-key-writes
  - lease-unit
  - settings-records
---

# Postgres proof

Adds the nightly driver that proves on Postgres what SQLite's writer lock makes true by construction. Delivers
`engineering:postgres-locking-proof` and `product:postgres-writes-hold`'s evidence. Spec
[proof.md](../spec/proof.md#postgres-driver-nightly).

## Change

- `scripts/check_runner_uow_postgres.py` runs each case in the spec's driver table on two connections against a migrated
  runner store, the three unique-key first writes included.
- `.github/workflows/postgres-uow-concurrency.yml` runs it beside the hub driver, daily and on dispatch, never on a pull
  request or a `master` push.
- The verification matrix declares it as `blizzard:postgres-runner-uow-concurrency`; each gap it closes is removed from
  `gaps.md`. A mechanism found broken is fixed here.

## Acceptance

- The driver passes on Postgres for every case (`blizzard:postgres-runner-uow-concurrency`).
- The workflow lints, and its existing guard test fails on a pull-request or push trigger (`blizzard:ci-workflows`,
  `blizzard:unit-test`).
- The verification matrix and `gaps.md` edits resolve (`blizzard-context:reference-lint`,
  `blizzard-context:registry-drift`).
