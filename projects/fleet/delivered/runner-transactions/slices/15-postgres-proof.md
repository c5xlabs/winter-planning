---
name: postgres-proof
depends-on:
  - unique-key-writes
  - lease-unit
  - settings-records
external: github:paul-gross/blizzard#2754
---

# Postgres proof

Adds the nightly driver that proves on Postgres what SQLite's writer lock makes true by construction. Delivers
`engineering:postgres-locking-proof` and `product:postgres-writes-hold`'s evidence. Spec
[proof.md](../spec/proof.md#postgres-driver-nightly).

## Change

- `scripts/check_runner_uow_postgres.py` runs each case in the spec's driver table on independent connections against a
  migrated runner store, including hosting exclusion, runner settings compare-and-set with history, and the three
  unique-key first writes.
- `.github/workflows/postgres-uow-concurrency.yml` runs it beside the hub driver, daily and on dispatch, never on a pull
  request or a `master` push.
- The verification matrix declares it as `blizzard:postgres-runner-uow-concurrency`; each gap it closes is removed from
  `gaps.md` only to the extent proven. Keep unrelated migration and runtime gaps. A mechanism found broken is fixed
  here.

## Acceptance

- The driver passes on Postgres for every case (`blizzard:postgres-runner-uow-concurrency`).
- The workflow lints, and its existing guard test fails on a pull-request or push trigger (`blizzard:ci-workflows`,
  `blizzard:unit-test`).
- The verification matrix and `gaps.md` edits resolve (`blizzard-context:reference-lint`,
  `blizzard-context:registry-drift`).
