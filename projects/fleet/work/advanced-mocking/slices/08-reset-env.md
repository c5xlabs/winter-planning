---
name: reset-env
external: github:paul-gross/blizzard#2595
depends-on:
  - apply-engine
  - forge-seed-routes
  - hub-offline-cutoff
code:
  - blizzard-mock/src/blizzard_mock/mock_data/cli.py::reset
  - blizzard-mock/src/blizzard_mock/mock_data/domain/seeding.py::hub_reset_boundary
  - blizzard-mock/src/blizzard_mock/mock_data/internal/reflected_store.py::ReflectedStore
  - blizzard-mock/src/blizzard_mock/fixture_workspace/service.py::FixtureWorkspaceService
  - blizzard-mock/src/blizzard_mock/harness/engine.py::FENCE_MARKER_FILENAME
---

# `reset --env`

Builds spec [Reset](../spec/fixture-format.md#reset): `reset --env` empties an env and returns it to what a fresh `up`
gives it, delivering the reset bullets of `product:starter-world` and the reset bullet of
`engineering:offline-cutoff-setting`. `reset --store` is unchanged.

## Change

- `reset --env <name>` runs steps 0 to 6 of Reset: refuse unless the env's hub, forge, and runner answer; reset the hub
  store to its boundary, delete its `hub_event_log` rows, set every `work_item_sequence.next_ref` to 1, and delete the
  ledger; mint the fixture workspace again with `$BZ_WORKSPACE_DIR` as its winter source and write the harness fence
  marker in `$BZ_WORKSPACE_ROOT`; `POST /_seed/reset`; `POST /api/admin/graphs/sync`; apply the env shell; restart the
  env's runner and wait for it to register.
- A graph sync answering `ok: false` exits 4 naming each failed tenant and graph; a runner not registered within 120 s
  exits 4; a failed env shell apply exits with the apply's code. Every step is idempotent, so a rerun finishes it.
- In `blizzard-context`, `verification/blizzard/manual.md` makes steps 1 and 2 of `blizzard:manual-hub`'s loop walk
  `blizzard-mock-data reset --env <env>`, and `tooling/store-seeding.md` and `verification/blizzard/tools.md` name
  `reset --env` beside `reset --store`.

## Acceptance

- On an env holding people, issues, pull requests, an issue opened by hand through the forge's REST routes, graphs, and
  a ledger, `reset --env` leaves: the hub store at its boundary with no events and every `next_ref` at 1; no ledger; no
  issue or pull request on the forge; the origins holding the two toy repositories as first created; the packaged
  graphs; the env shell's records linked to `default`; and the env's runner registered under the id its host file names,
  unpaused (`blizzard-mock:unit-test-scoped` for the steps; the result walked in the env with `tool:service-up`).
- After the reset, the runner store the env's runner reads holds none of the leases, asks, takeovers, or transcript
  segments its earlier store held.
- People, tenants, hub-wide settings with `runner_offline_after_seconds` among them, and each tenant's `default` project
  and urgency as last edited are as they were before the reset.
- With the hub, the forge, or the runner down, it exits 2 naming that service and changes nothing.
- After a reset, the next hub item reads `hub#1` and the next forge issue is number 1.
- A graph sync answering `ok: false` exits 4 naming the tenant and graph, and a rerun finishes the reset.
- `blizzard:manual-hub`'s loop walk passes as `manual.md` now writes it; `blizzard-context:reference-lint` and
  `blizzard-context:registry-drift` pass.
