---
name: service-logs-backlog
external: github:paul-gross/winter#426
depends-on:
  - service-restart-command
---

# The `service logs` backlog

Adds `service logs PATTERNS... [--tail N|all] [--since] [--until] [--timestamps]`, its row of command-surface.md without
`--follow`, as [provider-contract.md](../spec/provider-contract.md), Logs, gives the backlog: bounds resolved once,
patterns routed as Restart routing, the routed providers drained one after another in provider order, the binary's
per-record drop and render, and one tail over every provider's rendered lines. Delivers the attribution, selection, and
backlog bullets of `product:aggregate-service-logs` and the timestamp half of `engineering:service-stream-lifecycle`,
under `decision:running-environments/service-orchestration/log-selection-policy`.

## Change

- `crates/core/src/commands/service/logs.rs` registers `logs` with required `PATTERNS`, `-n`/`--tail` (default `200`, a
  positive integer or `all`), `--since`, `--until`, and `-t`/`--timestamps`; an invalid value is the usage error of
  command-surface.md. `--follow` is not registered until `service-logs-follow`. A duration bound is resolved against the
  clock once, before any provider is called.
- `services/logs.rs` holds `LogsEnd` and `logs`, as provider-contract.md gives them; `lib.rs` gains
  `pub use services::logs::{LogsEnd, logs as service_logs};`, permanent, and `structure.md` gains its row.
  `service_logs` runs `active`, builds the index once with `ReadDeclared::WhenSeveral`, and writes every warning and
  diagnostic; the command file's one domain call is `service_logs` with stdout as `out`, and it maps the `LogsEnd` to a
  `Termination`, so a unit test hands the entry test implementations and a buffer.
- No active provider, `RemovedLayout`, and a name two providers declare give their one diagnostic through the renderer
  `service-status-command` adds, exit 1, and no `logs` call; the collision and the failed-`declared` warning come from
  one index, which reads `declared` only with two or more providers.
- Routing: one provider gets every pattern; two or more get the patterns that match a service they own, through the
  routing `service-restart-command` adds; a pattern matching none gives one diagnostic naming it and the others are
  still served; when a provider's `declared` failed and no provider is routed, `LogsEnd::Unrouted`, exit 1, and no call.
- Each routed provider's `logs` writes `LogRecord`s to a sink of the command's; the binary drops a record whose
  `<env>/<svc>` matches no pattern segment-wise, and one whose `ts` lies outside `since..until`, both inclusive. A
  record with no `ts` is kept, and one warning on stderr says the time bounds were partly applied.
- Render: `[<ts> ][<env>/<svc> | ]<msg>`; `<ts>` only with `--timestamps`, as `%Y-%m-%dT%H:%M:%SZ`, and a record with no
  `ts` gets none with one warning; the prefix unless the patterns are exactly one literal `<scope>/<service>`.
- The last N rendered lines over every provider, or all, are printed after the last provider returns. A failed provider
  gives one diagnostic naming it and its code, its peers still run, and the exit is the first failure's code.
- A closed stdout ends as `Termination::BrokenPipe`.
- The command defers the interrupt for the backlog, as runtime.md lets `service logs` do; each provider's `logs` sees it
  through `Interrupts`, returns, and reaps what it started, and the command ends as `Termination::Interrupted`, exit
  130, printing nothing more.
- `crates/core/topics/service/logs.md`, listed in `service.md`: tail over the combined lines, time filters on
  timestamped lines alone.

## Acceptance

- Component tests through `InProcess`: `service logs` with no pattern exits 2; `--tail 0`, `--tail x`, and
  `--since yesterday` exit 2; `service logs alpha/api` over no provider configuration exits 1 naming the three paths,
  and with the old tmux layout alone exits 1 naming both tmux paths.
- Unit tests over two test implementations: both declaring `Env` `api` gives the collision diagnostic, exit 1, and no
  `logs` call; tmux's `declared` failing writes its one warning and docker is still served.
- A unit test over two providers: `logs alpha/api alpha/nope` writes one diagnostic naming `alpha/nope` and still prints
  `alpha/api`'s records.
- A unit test: tmux's `declared` failing with tmux the only owner of the patterns answers `LogsEnd::Unrouted`, the
  command exits 1, and no `logs` call is recorded.
- A unit test: an interrupt noted while a provider writes its backlog ends `Termination::Interrupted`, exit 130.
- A unit test: a sink whose stdout write fails as closed ends `Termination::BrokenPipe`.
- Unit tests over two test implementations writing records: `--tail 3` prints the last three lines of docker's then
  tmux's records together; `--tail all` prints every line, docker's first; a record of a service no pattern names is
  dropped.
- Unit tests of the render: `alpha/api` alone prints bare messages; `alpha/*` prints `alpha/api | msg`; `--timestamps`
  prints `2026-01-01T00:00:00Z alpha/api | msg`, and a record with no `ts` prints none and one warning.
- Unit tests of the bounds: `--since 2026-01-01T00:00:00Z` keeps a record at that instant and drops one a second
  earlier; a record with no `ts` is kept and one warning is written; `--since 5m` is resolved once.
- A unit test: a failing docker `logs` gives its diagnostic, tmux's lines still print, and the exit is docker's code.
- The topic coverage test passes with `service/logs`.
- `cargo dev gate slice` exits 0.

## Out of scope

- `--follow`: `service-logs-follow`.
- Native tail, since, and until within one backend, and the fairness of one provider's own streams: each provider epic.
