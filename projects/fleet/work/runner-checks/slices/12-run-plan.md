---
name: run-plan
depends-on: [check-plan, check-supervisor, report-contract, shell-lease]
code:
  - blizzard/src/blizzard/runner/lifecycle/advance.py::AdvanceSweep
  - blizzard/src/blizzard/runner/node_steps/submissions.py::Completion
---

# Execute one admitted selection

Join [execution Flows](../spec/execution.md#flows) to [report Interfaces](../spec/report.md#interfaces) for
`product:check-selection`, `product:check-routing` and `product:empty-selection`. Enforce
`engineering:selection-snapshot`, `engineering:workspace-binding` and `engineering:failure-boundary`.

## Change

- With the execution cases, document changed eligibility and empty-selection behavior in
  `blizzard-context:/domain/graphs/nodes.md`, result routing in `graphs/edges.md` and per-stream limits in
  `artifacts.md` under that domain root.

- On confirmed admission, get one plan, preflight all selected worktrees and snapshot eligibility before launching.
- Run commands in plan order without blocking heartbeat or losing agent edits. Continue through failed checks.
- Commit the report submission and submitted event together. Route operational errors through the attempt budget.
- Extend the shell sweep fixture with an admitted plan. Register and exercise running-before-release, active-command,
  captured-before-buffer and buffered-before-flush points (`bzh:crash-point-registry`).

## Acceptance

- `blizzard:component-test-scoped` (`tests/component/runner/lifecycle/test_shell_run.py`): use a mixed plan to verify
  overrides, per-name order, workspace once, always without base inspection and unchanged eligibility after an earlier
  command generates files.
- `blizzard:component-test-scoped` (`tests/component/runner/lifecycle/test_shell_run.py`): empty and filtered plans
  spawn nothing. Verify independent configured deadlines, 600-second default, later commands after a timeout, and no
  launch after ownership loss.
- `blizzard:component-test-scoped` (`tests/component/runner/lifecycle/test_shell_run.py`): a read or binding failure
  identifies the target, never fabricates an empty success and escalates at exhaustion. A fresh attempt recomputes
  changes.
- `blizzard:component-test-scoped` (`tests/component/runner/lifecycle/test_shell_run.py`): discarded prefix sentinels
  from both streams occur in neither logs, traces, transcripts, buffered reports nor outgoing hub payloads.
- `blizzard:crash-sweep-ci`: select the active-command and buffered points. Recovery proves cleanup or quarantines,
  never running concurrent trees or retrying a buffered result.
