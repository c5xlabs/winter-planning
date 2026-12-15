# Dashboard plugin assumptions

## Action admission (assume:plugin-action-admission)

An operator can wait for a running workspace mutation to finish before triggering another action, including opening an
editor. `product:workspace-dashboard/actions/selection-actions` does not distinguish read-only shortcuts from programs
that can change a worktree.
