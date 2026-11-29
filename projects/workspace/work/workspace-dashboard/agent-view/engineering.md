# Dashboard agent view engineering requirements

For `epic:workspace-dashboard/agent-view`.

## Mutations retain operation authority (engineering:dashboard-action-authority)

Dashboard actions use the same target validation and conflicting-update safeguards as the corresponding non-interactive
operation, including conflicts with another process; a UI-local lock alone does not establish authoritative safety.
Terminal handoff, non-interactive input, cancellation, and partial completion preserve the selected operation's actual
state rather than inventing rollback or completion when the view closes. Serves `product:dashboard-deliberate-actions`.
