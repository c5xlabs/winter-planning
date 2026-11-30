---
name: live-update
external: github:paul-gross/winter#488
depends-on:
  - fresh-start
---

# `up` of a live instance

Adds Live update of [lifecycle-and-recovery.md](../spec/lifecycle-and-recovery.md), Up: enabling the selection beside
the running processes and starting selected processes that have stopped, with the Update effects that follow from
Definition identity ([supervisor-config.md](../spec/supervisor-config.md)). Delivers the repeated-up bullet of
`product:process-compose-instances` and the keep-unrelated-running half of the partial-up bullet of
`product:process-compose-launch`, under
`decision:running-environments/provider-process-compose/supervisor-compatibility` for what `project update` does with
each definition.

## Change

- `up` of a `Live` instance replaces the failure of `fresh-start`: every running process, status other than `Completed`,
  `Error`, `Skipped`, or `Disabled`, stays enabled whether selected or not; Waves run over the selection less the
  running ones; an empty set still applies the file once.
- Then it lists again and, wave by wave over the whole selection, names sorted within a wave, sends `process start` to
  each selected process whose status is `Completed`, `Error`, `Skipped`, or `Disabled`. A failed or malformed second
  list starts nothing.

## Acceptance

- Unit tests through `ServiceProvider` with a recording program port: a live instance with `api` running and `web` not
  selected keeps `api` enabled and leaves `web` disabled; a selected `api` reported `Completed` gets
  `process start api`; an `up` with nothing new to enable runs one update; a malformed second list sends no start.
- A unit test over the in-memory host of `epic:running-environments/service-orchestration`, its pids scripted, and a
  recording program port: an `up` after another on one scope takes the lock again, finds the first's instance `Live`,
  and makes no launch call. That the lock orders two concurrent `up` calls is `socket-and-lock`'s component test.
- `cargo dev gate slice` exits 0.

## Out of scope

- The supervisor keeping an unchanged process's pid and restarting a changed one: process-compose 1.122.0's own
  behaviour, exercised by hand in `supervisor-guidance`.
