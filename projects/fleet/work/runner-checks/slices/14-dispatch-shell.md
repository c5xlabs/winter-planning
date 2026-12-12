---
name: dispatch-shell
depends-on: [run-plan, deliver-result]
code:
  - blizzard/src/blizzard/runner/lifecycle/fill.py::BindingFill
  - blizzard/src/blizzard/runner/lifecycle/spawn.py::Spawner
  - blizzard/src/blizzard/runner/loop/steps.py::Resume
  - blizzard/src/blizzard/hub/domain/execution/envelope.py::Arrival
---

# Dispatch shell work and hand evidence back to agents

Connect [graph Interfaces](../spec/graph.md#interfaces), [execution Flows](../spec/execution.md#flows) and
[report consumers](../spec/report.md#flows) for `product:runner-modes`, `product:check-artifact` and
`product:execution-location` under `engineering:mode-compatibility`.

## Change

- Advertise support only with capable providers and supervisor primitives. Select shell work without model quota.
- Branch before harness preparation on claim, continuation and recovery. Retain the held environment across same-route
  edges; never resume an unproven handoff (`engineering:workspace-binding`).
- State provider eligibility in the admission section routed from `blizzard-context:/domain/execution.md` and report
  instructions on fresh and resumed turns in `blizzard-context:/domain/artifacts.md` with the dispatch cases.
- Supply the accepted source node and report epoch to the next agent, including a resumed session.

## Acceptance

- `blizzard:component-test-scoped` (`tests/component/runner/lifecycle/test_shell_dispatch.py`): a shell-only path works
  without a model. Unsupported providers never opt in; temporary quota loss waits at an agent successor without cleaning
  the workspace.
- `blizzard:component-test-scoped` (`tests/component/runner/lifecycle/test_shell_dispatch.py`): on either edge, the
  agent can read the correct report and resume its own lineage. An incomplete binding enters recovery instead of
  checking a clean checkout.
- `blizzard:component-test-scoped` (`tests/component/runner/lifecycle/test_shell_dispatch.py`): simulate refused
  authored, intended and follow-latest handoffs with uncommitted edits; no release, new checkout or shell launch.
