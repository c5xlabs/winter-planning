# Maintain graphs and scheduled work

For `epic:rust-hub-cli/automation`.

## Keep graph and schedule identities stable (product:automation-parity)

Agents can change the definition of future work without rewriting active runs.

Acceptance:

- Mint accepts a file or stdin and retains validation warnings and errors. Inspect, follow-latest, enable, retire and
  administrator sync preserve their distinct scope.
- Routine reads include linked scopes. Adding or removing a link twice preserves the existing no-op behavior. A manual
  run returns its own work reference.
- Changing a chore keeps its ID; removing and adding it again creates a new one. Errands, sweeps, trends and proposal
  counts preserve their filters and windows.
