# Dashboard agent view requirements

For `epic:workspace-dashboard/agent-view`.

## Inspect resolved agent settings (product:dashboard-agent-inspection)

An engineer can see the resolved agent model and effort, where those values came from, and whether generated copies
match the current declarations.

Acceptance:

- The dashboard and non-interactive agent inspection agree on defaults, overrides, effective values, and unmatched
  override targets, with an understandable source legend.
- Reopening or explicitly refreshing the agent view reads current effective configuration and generated-copy state.
- Refreshing in place keeps the focused table and row.
- Load failures remain visible and inspectable without taking down the workspace overview.

## Reconcile the workspace from agent inspection (product:dashboard-deliberate-actions)

An engineer who sees stale or missing generated copies can reconcile the workspace from the agent view and know what it
acted on and how it ended.

Acceptance:

- Merely opening or refreshing a screen never reconciles, provisions, starts services, or runs a mutating action.
- Reconciliation uses the current effective configuration and applicable safety rules, not those the dashboard launched
  with; unavailable prerequisites are refused rather than worked around.
- Pressing the key again or reopening the view cannot launch a second run while one is in flight; completion is reported
  once, and the agent view reloads afterward, including one reopened mid-run.
- Slow work remains visibly running rather than being reported successful or cancelled solely because a warning timer
  elapsed.
- The run's output and any prompt that reads standard input do not take over the dashboard; a prompt that opens the
  terminal directly is outside this promise under `decision:workspace-dashboard/agent-view/action-concurrency`.
- Leaving a screen or quitting does not strand the terminal or report interrupted/unfinished work as complete; the
  cancellation or continuation policy is owned by `decision:workspace-dashboard/agent-view/action-concurrency`.
