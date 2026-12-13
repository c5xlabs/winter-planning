---
name: check-plan
depends-on: [definition-store, route-admission]
code:
  - blizzard-mock/src/blizzard_mock/mock_runner/domain/gateway.py::IHubGateway
  - blizzard/src/blizzard/hub/api/fleet.py::get_envelope
  - blizzard/src/blizzard/hub/domain/execution/facts.py::FactIngestService
  - blizzard/src/blizzard/runner/hub/client.py::IHubClient
---

# Resolve a fenced check plan

Build [execution Interfaces](../spec/execution.md#interfaces) for `product:check-selection`, `product:empty-selection`
and `product:changed-repositories` under `engineering:selection-snapshot` and `engineering:effective-base`.

## Change

- Include credential-free, forge-qualified clone origins in each repository candidate, never just owner and name.

- Add the plan endpoint to the parity table, mock hub and mock runner gateway with matching fence errors
  (`bzh:wire-change-extends-mock`). Cover the mock drive surface wherever extended.

- State selection order, captured bases and inspection refusals in `blizzard-context:/domain/projects.md` with plan
  component cases (`bzh:owed-claims-landed`).

- Register declared problem types, regenerate the board client and include the plan endpoint change note under
  `blizzard/changes/README.md`.

- Add the plan route, runner client and strict shell fence shared with fresh completion.

- Resolve distinct names in order against active owners, with captured target branches and one workspace entry per
  matching name. Keep command bodies out of diagnostics.

## Acceptance

- `blizzard:component-test-scoped` (`tests/component/hub/api/test_check_plan.py`): identical coordinates on different
  forges produce distinct origin sets with no credentials.
- `blizzard:service-test-scoped` (pytest `tests/service/wire/test_parity_guard.py`,
  `tests/service/wire/test_check_plan.py`): verify endpoint parity and drive the real client through a mock success and
  stale fence, and the mock runner through a real hub refusal.
- `blizzard-mock:unit-test-scoped` (`tests/test_wire_parity.py`): verify plan shapes against sibling Blizzard.
- `blizzard:component-test-scoped` (`tests/component/hub/api/test_check_plan.py`): verify exact matches, repeated and
  absent names, stable order, newly linked repositories, retired links, changed overrides and preserved branches after
  an edit and restart.
- `blizzard:component-test-scoped` (`tests/component/hub/api/test_check_plan.py`): refuse missing or stale lease, wrong
  tenant, route, epoch, token or node even in warn mode; distinguish an unreadable collection from an empty plan.
- `blizzard:openapi-drift`: the fleet operation and typed failures match the exported contract.
- `blizzard:component-test-scoped` (`tests/component/hub/api/test_check_plan.py`): verify no-store on success and actual
  status, registered type, title, detail and instance on failures without command or token disclosure.
- `web:client-drift` and `blizzard:change-notes`: generated client and release note cover the plan route.
