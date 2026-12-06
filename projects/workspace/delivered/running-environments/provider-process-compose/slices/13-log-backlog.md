---
name: log-backlog
external: github:paul-gross/winter#493
depends-on:
  - declaration-loader
  - supervisor-calls
  - restart-action
  - status-action
  - epic:running-environments/service-orchestration
---

# `logs`: service selection, line reading, and the backlog

Adds the provider's `logs` without follow, from [observation-and-logs.md](../spec/observation-and-logs.md), Logs: steps
1 to 4, Line, Backlog, and `poll` with its reset rules, writing `LogRecord`s to the `LogSink` of
[provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md),
Logs, and wires `ServiceProvider::logs` to it. It reuses `parse_pattern` of `restart-action` and `parse_time` of
`status-action`. Delivers the attributable-timestamp, time-bound, and tail bullets of
`product:process-compose-observation` and its part of `product:aggregate-service-logs`, under
`decision:running-environments/provider-process-compose/reference-corrections`, which registers that a wildcard scope is
refused, that no scope is taken from the caller's `WINTER_ENV`, and the inode and first-line reset of `poll`.

## Change

- `logs::logs(call, patterns, options, sink)`: every pattern parsed by `parse_pattern`, a wildcard scope being
  `ScopeNotConcrete` before any read; the presence check; the declarations load.
- Per scope in first-seen order, the services are the sorted union of the declared names and the stems of the regular
  `*.log` files under `<state>/logs`, kept when `<scope>/<name>` matches a pattern segment-wise.
- `Cursor`, `FileIdentity`, and `poll`: a file `file_id` cannot find yields no lines; otherwise `read_from` from the
  offset, doubling the read until it holds a `\n` or reaches the end, returns the complete lines and leaves a trailing
  partial line unread. The first complete line read from offset 0 becomes `first_line`. `poll` lands whole: it resets a
  cursor to offset 0, with a new identity and no first line, when the device or inode differs, the length is below the
  offset, or the first `len(first_line)` bytes differ from `first_line`; with no identity yet it takes the file's and
  keeps the offset. A backlog cursor starts with no identity, so only follow meets a reset.
- Line: UTF-8 with invalid sequences replaced; a JSON object gives `msg` from `message`, one trailing `\n` and then `\r`
  removed, and `ts` from `time` through `parse_time`; any other non-blank line is its own `msg` with no `ts`; blank
  lines are dropped. Every record carries the scope and the file's service.
- Backlog: per service every complete line from 0, kept when `ts` is none or within `since..=until`, then `tail`; per
  scope the services' records merged by `ts` with untimed first, a stable sort, and written to the sink in order. A sink
  answering `Closed` ends the action with `Ok`.
- An `io::Error` other than `NotFound` from `list_dir` or `read_from` skips that path with one warning naming it and the
  cause. `logs` makes no supervisor call, takes no lock, and writes and creates nothing.
- With `options.follow`, until `log-follow` lands, `logs` answers `ProviderFailure { exit: 1 }` naming the action before
  any file is read.

## Acceptance

- Unit tests through `ServiceProvider` over the in-memory host of `epic:running-environments/service-orchestration`: two
  services whose JSON lines interleave in time are merged by time per scope, an untimed line first; `Last(1)` keeps the
  last line of each service; `since` and `until` equal to a line's time keep it.
- Unit tests of Line: `{"message":"x\r\n","time":"…"}` gives `x` with its time; `{"message":""}` and a blank line are
  dropped; a plain line is kept untimed; invalid UTF-8 is replaced, not dropped.
- Unit tests of `poll`: a file ending without `\n` yields the complete lines and, once the terminator is appended, the
  rest; a 200 000-byte line is read whole; an absent file yields nothing.
- Unit tests of the reset in `poll`: a file truncated and rewritten past the old offset before the next poll is read
  from 0; a file replaced by a new inode is read from 0; an appended file continues from the offset; an empty file after
  a truncation sets no first line until a complete line arrives.
- Unit tests: `logs */api` is `ScopeNotConcrete` with no file read and with `WINTER_ENV` set in the snapshot; a log file
  of an undeclared service is read; an unreadable log directory writes one warning and other scopes are still read; a
  sink that closes after the first record ends the action with `Ok`.
- `cargo dev gate slice` exits 0.

## Out of scope

- Follow rounds, fairness, and stop: `log-follow`.
