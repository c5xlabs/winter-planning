# Dashboard agent view engineering requirements

For `epic:workspace-dashboard/agent-view`.

## What already holds

- `epic:agent-ready-operation/agent-model-resolution` owns the resolution `winter agents` prints, and
  `epic:agent-ready-operation/harness-projection` the generated-copy state it adds; the agent view renders both and
  resolves nothing itself.
- `epic:parallel-workspaces/workspace-bootstrap` owns the bare `ws init` reconciliation the view runs.
- `epic:agent-ready-operation/executable-extensions` leaves the standard input and `GIT_TERMINAL_PROMPT` of an init run
  started in the dashboard to this epic.

## Brief requirements

- engineering:dashboard-init-isolation — A dashboard init run is non-interactive as
  `decision:workspace-dashboard/agent-view/action-concurrency` sets out, and none of its output reaches the terminal.
  Serves `product:dashboard-deliberate-actions`.

## Mutations retain operation authority (engineering:dashboard-action-authority)

A dashboard init run is the same reconciliation the bare `ws init` runs, with the same safety checks and refusals; the
dashboard's one-run-at-a-time rule is added to them and replaces none. Serves `product:dashboard-deliberate-actions`.

Acceptance:

- A repository that the bare `ws init` refuses or fails to reconcile is refused or failed the same way by a dashboard
  run, and the run's report names it as the bare `ws init` does: the repository, or, where that run names only the
  target that failed, the target.
