# Inspect and exercise a running host

For `epic:rust-runner-cli/status`.

## Select a live runner (product:status-parity)

The operator can distinguish an unreachable daemon from a reachable runner that has lost contact with its Hub.

Acceptance:

- A selector can name a runner or its ID. Missing, ambiguous, starting and unavailable runners retain distinct
  diagnostics. Omission selects the only runner listed by the host, never the first available runner among several.
- Status includes held environments, capacity, leases, open asks and takeovers, escalations, pauses and connectivity
  even during a Hub outage.
- Selftest reports each check and returns failure on an unsuccessful run. Tick distinguishes a host pass from a runner
  pass and never runs the loop locally.
