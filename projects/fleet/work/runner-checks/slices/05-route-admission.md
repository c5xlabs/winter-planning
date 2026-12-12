---
name: route-admission
depends-on: [node-mode]
code:
  - blizzard-mock/src/blizzard_mock/mock_runner/domain/gateway.py::IHubGateway
  - blizzard/src/blizzard/hub/domain/execution/eligibility.py::EligibilityCheck
  - blizzard/src/blizzard/hub/domain/execution/claim.py::ClaimAdmission
  - blizzard/src/blizzard/hub/api/fleet.py::peek_matched_queue
  - blizzard/src/blizzard/wire/runner.py::RunnerRegistrationRequest
---

# Admit only compatible routes

Apply [graph Interfaces](../spec/graph.md#interfaces) to `product:runner-modes` under `engineering:mode-compatibility`.
Support defaults to absent until a capable runner advertises it.

## Change

- Extend mock hub and runner registration, peek, claim and held-route support (`bzh:wire-change-extends-mock`).
- Land the eligibility and downgrade refusals in the claim section routed from `blizzard-context:/domain/execution.md`
  with the admission cases below (`bzh:owed-claims-landed`).

- Migrate registration and route storage with false defaults, regenerate clients and include the wire change note under
  `blizzard/changes/README.md`.

- Add registration, peek and claim opt-ins, persisted registration and route bits, and shell entry hints.
- Enforce graph support and reachable agent eligibility on peek, explanations and locked claims. Guard all shell
  envelope paths including recovery and downgrade.

## Acceptance

- `blizzard:service-test-scoped` (pytest `tests/service/wire/test_shell_admission.py`): drive both mock counterparts
  with legacy and opted-in requests, including withdrawal between peek and claim.
- `blizzard:unit-test-scoped` (`tests/unit/hub/domain/execution/test_shell_admission.py`): distinguish shell-only from
  shell-first graphs with unsupported agent lineages; traverse cycles and stop at graph boundaries.
- `blizzard:component-test-scoped` (`tests/component/hub/api/test_shell_admission.py`): old or withdrawn support blocks
  claims and recovery, including a registration change after peek. Legacy graphs still claim and held work is not
  discarded.
- `blizzard:compat` and `blizzard:openapi-drift`: registration and route changes are additive across skew.
- `blizzard:component-test-scoped` (`src/blizzard/hub/store/migrations/tests/`): verify old rows default off, rerun and
  downgrade preserve preexisting registrations and routes.
- `web:client-drift` and `blizzard:change-notes`: client and note cover both opt-ins and queue hints.
