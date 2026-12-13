# Dashboard agent view decisions

## Action concurrency and exit (decision:workspace-dashboard/agent-view/action-concurrency)

**Decider:** product owner and engineering

Mutating actions follow the reference tool: one runs at a time for the whole session, and a warning appears after 60 s
without cancelling the action. A run is non-interactive: child processes get an empty standard input and git's terminal
credential prompt is disabled, and a prompt that opens the terminal directly, such as ssh's, is not intercepted.
Quitting restores the terminal at once, then waits for work still in flight to finish before the dashboard exits, a
reconciliation run included; nothing it finishes is reported. The reference waits for its refresh and detail work the
same way but abandons a reconciliation run, so waiting for one is a registered deviation.
