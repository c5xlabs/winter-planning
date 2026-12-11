---
name: scenario-retirement
external: github:paul-gross/blizzard#2608
depends-on:
  - starter
  - rehearsal-create-seed
code:
  - blizzard-mock/src/blizzard_mock/mock_data/cli.py::scenario
  - blizzard-mock/src/blizzard_mock/mock_data/cli.py::scenario_board
  - blizzard-mock/src/blizzard_mock/mock_data/cli.py::scenario_fleet
  - blizzard-mock/src/blizzard_mock/mock_data/domain/hub/scenario_seed.py::compose_board_scenario
  - blizzard-mock/src/blizzard_mock/mock_data/domain/runner/scenario_seed.py::compose_runner_fleet
  - blizzard-mock/tests/test_pin_mock.py::test_the_stress_multi_question_chunk_is_an_already_waiting_on_human_chunk
  - blizzard/tests/service/mock_fleet/test_mock_data_seeding_service.py::test_scenario_board_status_composition_agrees_with_the_hub_and_survives_a_concurrent_write
---

# Retire `scenario`

Removes `scenario board` and `scenario fleet`, delivering the closing bullet of `product:scenario-retirement` and the
rows of spec [Workspace and harness changes](../spec/starter-package.md#workspace-and-harness-changes) that land with
`scenario`'s removal. This is the breaking change: a caller of either verb stops working. blizzard-mock declares no
breaking-change policy for its CLI, so every caller moves in this change. The upgrade rehearsal no longer calls
`scenario` once `rehearsal-create-seed` lands (`decision:advanced-mocking/rehearsal-seeding`).

## Change

- `blizzard`: the `scenario board` test in `tests/service/mock_fleet/test_mock_data_seeding_service.py` goes, and its
  `create` tests stand. This change lands before, or with, the blizzard-mock one, since blizzard's service tier runs
  against the sibling blizzard-mock and its `master`.
- `blizzard-mock`: the `scenario` group and its two verbs go, with the composers only they use and their tests; both
  verbs go together, since `runner/scenario_seed.py` reads `hub/scenario_seed.py`'s `STATUS_ORDER`. Composers the
  activity kind uses stay. The mock-data README drops the verbs, and the top-level `README.md`'s `mock_data` row stops
  describing it by `scenario board`. In `tests/test_pin_mock.py`, the pinning test built on `compose_board_scenario`
  goes with it.
- `blizzard-context`: `tooling/store-seeding.md` loses its `scenario` sections, and `verification/blizzard/tools.md` its
  `scenario` bullet; `blizzard-mock:manual-seeded-board` and `blizzard-mock:manual-seeded-fleet` in
  `verification/blizzard/manual-mock.md` seed with `starter`, and the setups that cite them in
  `verification/blizzard.md` and `verification/blizzard/manual-web.md` follow; the `scenario-seed-statuses` entry of
  `scripts/registry-copies.json` goes.

## Acceptance

- `blizzard-mock-data scenario` is an unknown command, and no composer that only `scenario` used remains
  (`blizzard-mock:unit-test`, `blizzard-mock:typecheck`).
- `blizzard:service-test-scoped` over `tests/service/mock_fleet/` passes against blizzard-mock with and without the
  removal.
- `blizzard-mock:manual-seeded-board` and `blizzard-mock:manual-seeded-fleet` pass as rewritten.
- `blizzard-context:reference-lint`, `blizzard-context:registry-drift`, and `blizzard:restatement-sweep` pass with no
  citation of `scenario`.
