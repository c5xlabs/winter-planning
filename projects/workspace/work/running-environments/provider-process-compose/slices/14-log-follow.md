---
name: log-follow
external: github:paul-gross/winter#494
depends-on:
  - log-backlog
---

# `logs --follow`: fair rounds and stop

Adds Follow from [observation-and-logs.md](../spec/observation-and-logs.md), Logs: rounds over every selected service of
every selected scope, at most 65 536 bytes per cursor a round, ending on the interrupt or a closed sink, over the `poll`
of `log-backlog`, whose inode and first-line reset it relies on between rounds. Delivers the follow and fairness bullets
of `product:process-compose-observation` and the follow half of `engineering:process-compose-observation-fidelity` and
`engineering:service-stream-lifecycle`, under
`decision:running-environments/provider-process-compose/reference-corrections`, which registers the fair follow, and
`decision:running-environments/provider-process-compose/supervisor-compatibility` for the truncation on restart.

## Change

- With `options.follow`, in place of the failure of `log-backlog`: after the backlog, `logs` keeps each cursor and runs
  rounds in (scope first-seen, service sorted) order, re-listing every selected log directory each round so a new file
  is followed from offset 0.
- Each line is passed through Line and the time bounds and written to the sink at once; `tail` is not applied.
- A round that writes no line sleeps 250 ms in slices of at most 100 ms. `call.interrupts.pending()`, checked every
  slice and between cursors, ends the action with `Ok`, as does a sink answering `Closed`. The provider starts no
  process and signals nothing.
- Each round polls every cursor through the `poll` of `log-backlog`, whose reset rules keep a cursor correct across a
  truncation or replacement between rounds.

## Acceptance

- Unit tests through `ServiceProvider` over the in-memory host of `epic:running-environments/service-orchestration`, its
  fake clock advanced by `sleep`: with scope `alpha` writing a line every round and scope `beta` writing one line,
  `beta`'s line is written within one round; a file growing by 1 MB a round yields at most one 65 536-byte read of it
  per round.
- A unit test through `ServiceProvider`: a followed file truncated by a restart between two rounds is read from its new
  first line, with no earlier line written twice.
- Unit tests: an interrupt noted during a sleep ends the action within 100 ms with `Ok`; a sink answering `Closed` ends
  it; a log file appearing during follow is read from its first line.
- `cargo dev gate slice` exits 0.
