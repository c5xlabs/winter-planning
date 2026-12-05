# Dashboard agent view requirements

For `epic:workspace-dashboard/agent-view`.

## Inspect resolved agent settings (product:dashboard-agent-inspection)

An engineer can see the resolved agent model and effort, where those values came from, and whether generated copies
match the current declarations.

Acceptance:

- The dashboard and non-interactive agent inspection agree on defaults, overrides, effective values, generated-copy
  state, and unmatched override targets, with the same source legend.
- Reopening or explicitly refreshing the agent view reads current effective configuration and generated-copy state.
- Refreshing in place keeps the focused table and row, and moving past the end of one table continues in the next.
- Load failures are shown on the agent view and kept in the session's failure history without taking down the workspace
  overview.

## Reconcile the workspace from agent inspection (product:dashboard-deliberate-actions)

An engineer who sees stale or missing generated copies can reconcile the workspace from the agent view and know how it
ended, naming each target that failed.

Acceptance:

- Merely opening or refreshing a screen never reconciles, provisions, starts services, or runs a mutating action.
- Reconciliation uses the current effective configuration and applicable safety rules, not those the dashboard launched
  with; a run whose configuration no longer loads fails and is reported rather than run against the launch-time one.
- Pressing the key again or reopening the view cannot launch a second run while one is in flight; completion or failure
  is reported once, a failure is kept in the session's failure history, and the agent view reloads afterward, including
  one reopened mid-run.
- A run is announced when it starts, and one still running after 60 seconds is reported as still running; that warning
  neither cancels it nor reports it finished.
- The run's output and any prompt that reads standard input do not take over the dashboard; a prompt that opens the
  terminal directly is outside this promise under `decision:workspace-dashboard/agent-view/action-concurrency`.
- Leaving a screen or quitting never strands the terminal or reports unfinished work as complete; quitting during a run
  restores the terminal and waits for the run to finish, under
  `decision:workspace-dashboard/agent-view/action-concurrency`.
