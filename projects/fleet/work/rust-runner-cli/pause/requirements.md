# Control new work on one runner

For `epic:rust-runner-cli/pause`.

## Distinguish pauses from usage limits (product:pause-parity)

An operator can change the intended local control without clearing other limits.

Acceptance:

- Pause leaves active workers and other runners alone. Start clears only the local pause, including when the Hub is
  offline.
- Clearing a subscription floor and clearing a runner floor identify different targets. A refused change never reports
  success.
- No command launches a service or changes the Hub pause.
