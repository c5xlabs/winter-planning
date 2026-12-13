---
name: deliver-result
depends-on: [shell-lease, report-contract]
code:
  - blizzard/src/blizzard/runner/lifecycle/drain.py::OutboundDrain
  - blizzard/src/blizzard/runner/lifecycle/advance.py::AdvanceSweep
---

# Replay shell submissions through the existing drain

Implement runner [report Flows and Data](../spec/report.md#flows) for `product:check-artifact` and
`engineering:visit-result`. Delivery retries keep the original lease fence.

## Change

- Handle refused workspace handoff as a held escalation, not a route-releasing migration
  (`engineering:workspace-binding`).

- Extend the shell sweep with a seeded pending submission and stub hub. Register shell points after remote apply before
  disposition, and after disposition before ack (`bzh:crash-point-registry`).

- Consume shell responses through existing outcome handlers before acknowledging the durable submission.

- Reconcile closed, superseded and pending leases across restart, binding recovery and transfer without a second queue.

## Acceptance

- `blizzard:component-test-scoped` (`tests/component/runner/lifecycle/test_shell_drain.py`): simulate lost responses and
  crashes before and after durable disposition. Resend the same payload only where needed, clear closed submissions and
  never rerun a command for delivery.
- `blizzard:component-test-scoped` (`tests/component/runner/lifecycle/test_shell_drain.py`): distinguish next,
  escalation, terminal, migration, supersession and live rejection with a stub hub; verify pending submissions exclude
  competing launches.
- `blizzard:crash-sweep-ci`: select both new points, verify one durable disposition and no command retry.
