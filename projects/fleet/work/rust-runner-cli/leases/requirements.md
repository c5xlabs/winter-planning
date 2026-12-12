# Carry a worker assignment across sessions

For `epic:rust-runner-cli/leases`.

## Use the assigned worker identity (product:leases-parity)

Worker commands preserve the injected runner, lease and hook behavior without reading operator credentials.

Acceptance:

- `work-items` and `pm-items` return one tracker entry per pointer. The alias warns on stderr. History excludes the
  in-flight step; questions, answers and operator notes appear oldest first.
- Ask records the question and optional choices before printing its ID. A refused ask cannot be reported as recorded.
- Missing identity or transport failure on heartbeat and session-end warns and exits zero. Ordinary worker reads and
  writes fail instead. An elicitation session does not signal worker completion.
