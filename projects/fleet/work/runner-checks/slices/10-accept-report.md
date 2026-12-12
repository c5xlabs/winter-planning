---
name: accept-report
depends-on: [check-plan, report-contract]
code:
  - blizzard-mock/src/blizzard_mock/mock_runner/domain/gateway.py::IHubGateway
  - blizzard/src/blizzard/hub/domain/execution/apply.py::ApplyService
  - blizzard/src/blizzard/hub/domain/execution/completion.py::stored_artifacts
  - blizzard/src/blizzard/wire/completion.py::CompletionSubmission
---

# Apply shell evidence with the transition

Extend [report Interfaces and Flows](../spec/report.md#interfaces) for `product:check-routing` and
`product:check-artifact` under `engineering:visit-result`.

## Change

- Mirror shell completions and escalation responses in mock hub and runner (`bzh:wire-change-extends-mock`).
- Carry validated reports through unresolved destinations and enforce the [handoff guard](../spec/report.md#flows) for
  `engineering:workspace-binding`. Document both outcomes in `blizzard-context:/domain/graphs/edges.md` and report
  retention in `blizzard-context:/domain/artifacts.md` alongside the apply cases.

- Register the duplicate shell submission race on migrated tables in `scripts/check_hub_uow_postgres.py`.

- Validate the sole node asset and derived choice for shell completions, using the strict plan fence under lock.
- Preserve accepted replay probes, atomic movement, escalation handling and node asset history.

## Acceptance

- `blizzard:service-test-scoped` (pytest `tests/service/wire/test_shell_completion.py`): submit a report through the
  mock runner gateway to a mock hub; verify accepted, replayed and refused bodies against real client decoding.
- `blizzard:component-test-scoped` (`tests/component/hub/domain/execution/test_shell_apply.py`): missing target and
  unsafe authored, intended and follow-latest landings each escalate once with no release. Replay after destination
  resolution still yields one report and no second movement.
- `blizzard:component-test-scoped` (`tests/component/hub/domain/execution/test_shell_apply.py`): refuse missing, extra
  or malformed evidence, mismatched choices and stale claimants under legacy token settings. A publication failure
  leaves both movement and artifact absent.
- `blizzard:postgres-uow-concurrency`: racing duplicate completions produce one transition and one version.
- `blizzard:component-test-scoped` (`tests/component/hub/domain/execution/test_shell_apply.py`): replay terminal and
  retained-route migration results without extra writes; a new visit appends a distinct report and preserves the
  original.
