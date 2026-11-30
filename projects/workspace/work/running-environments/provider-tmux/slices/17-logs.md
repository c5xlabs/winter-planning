---
name: logs
external: github:paul-gross/winter#463
depends-on:
  - target-resolution
---

# Backlog and follow of file and pane logs

Adds Logs and its Limits of [observation-and-logs.md](../spec/observation-and-logs.md): records from a file-mode
service's segments or a pane-mode service's capture, a sorted, bounded backlog, and a 250 ms follow loop over every
selected service. Delivers the mode, disclosure, and follow bullets of `product:tmux-observation` and attributable
records of `product:aggregate-service-logs`, under `engineering:tmux-capture-boundaries`. A line whose timestamp does
not parse having no timestamp is a registered deviation under
`decision:running-environments/provider-tmux/reference-corrections`. Pane follow and workspace-scope logs stay as the
reference has them (`decision:running-environments/provider-tmux/log-mode-support`).

## Change

- `services/tmux/logs.rs` holds the flow, with `FOLLOW_TICK` and `LogSource`, and `Tmux::logs` calls it.
- File source: segments oldest first, `<file>.<n>` highest first while `call.host.is_file`, then `<file>`; closed
  segments whole, the active file up to its last `"\n"`, whose end is the follow offset; empty lines dropped; text
  before the first TAB parsed as RFC 3339 is `ts` and the rest `msg`, else `ts` none and `msg` the line. An absent file
  gives nothing.
- Pane source: an owned session's capture, its non-empty lines, `Tail::Last(n)` keeping the last n, `ts` none; not
  owned, or a failed capture, is one warning naming the service and its pane.
- Backlog: per scope, records sorted stably by `ts`, those without first; `since` and `until` keep a record without
  `ts`; then the tail; then the sink. With follow, the same over every scope at once.
- Follow every 250 ms: a file whose length fell below its offset resets to 0 with one warning; at most 1 MiB per service
  per tick, cut after its last `"\n"`; a pane emits the lines past the count emitted before. The Limits warnings are
  written when follow starts with a pane-mode service selected.
- The loop ends `Ok` when `call.interrupts.pending()` or the sink answers `Closed`. `logs` defers interrupts, starts no
  child that outlives the call, and touches no service, session, or pane.

## Acceptance

- Unit tests through `Tmux::logs` over the in-memory host of `epic:running-environments/service-orchestration` and a
  recording `RunPrograms`: `api.log.2`, `api.log.1`, and `api.log` read oldest first; the active file's unterminated
  last line is held back; `2026-01-02T03:04:05.000006Z\tready` gives its `ts` and `ready`; a line without TAB, or with a
  bad time, has no `ts` and keeps its text.
- Unit tests of the backlog: records without `ts` sort first; `since` and `until` keep them; `Tail::Last(2)` keeps two.
- Unit tests of pane mode: an owned capture gives its lines; a session not owned is one warning and no record.
- Unit tests of follow: appended lines are written on the next tick; a shorter file resets with one warning naming it; a
  tick reads at most 1 MiB; a pane's new lines are written once; the pane warnings are written at follow start.
- Unit tests: a pending interrupt ends the loop `Ok` within one tick; a `Closed` sink ends it `Ok`; the recording shows
  no `send`, `kill`, or signal.
- `cargo dev gate slice` exits 0.

## Out of scope

- Merging providers' streams and the bounded queue: `epic:running-environments/service-orchestration`.
