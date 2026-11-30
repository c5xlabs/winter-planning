---
name: logs-backlog
external: github:paul-gross/winter#475
depends-on:
  - restart-action
---

# `logs` of docker containers, without follow

Builds `logs` of [observation-and-logs.md](../spec/observation-and-logs.md), Logs, for a backlog, on the collection of
`restart-action`: one reader per collected container, run one after another on the calling thread, each a `docker logs`
call carrying the tail and time bounds of `LogOptions`, every line a `LogRecord` attributed by its reader, never parsed
from the line. The logs row of [compose-calls.md](../spec/compose-calls.md), Calls, replaces `docker compose logs`, a
registered deviation under `decision:running-environments/provider-docker/reference-corrections`. Delivers the
time-bound, tail, and attribution bullet of `product:docker-health-and-logs`, the logs half of the launch-value bullet
of `product:docker-port-values`, and the attribution rule of
[provider-contract.md](../../service-orchestration/spec/provider-contract.md), Provider results. `logs-follow` adds
`--follow`.

## Change

- `logs(call, patterns, options, sink)` collects first; a refusal answers as it gives, and no reader starts.
- A pair with no container writes one note naming it; readers are the pairs' containers in order, each pair's in number
  order.
- A reader runs `logs --timestamps --tail <N|all> [--since T] [--until T] ID` through `stream_until`, Env `none`, null
  stdin, `Group::Own`, no interrupts; `T` is RFC 3339 in UTC with nanoseconds; `options.timestamps` is not passed on.
- A line is decoded as UTF-8 with invalid bytes replaced; one matching
  `^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z)\s+(.*)$` is a record with that `ts` and the rest as `msg`, any other
  a record with no `ts` and the whole line; `env` and `svc` are the reader's pair.
- `stop` answers true once `call.interrupts.pending()` or once the sink answered `Closed`; the reader is killed and
  reaped, and no later reader starts.
- A reader that cannot be started is code 1, `docker cannot be started: <cause>`; one ended by signal `n` is code
  `256 - n`, never success, under `decision:running-environments/provider-docker/reference-corrections`.
- The exit is the largest code of the pairs' failures and of readers that exited non-zero, a stopped reader having none;
  `Err` names each failed `<scope>/<svc>` and its code.

## Acceptance

- Unit tests over a fake program port: `tail 50` with `since` and `until` records
  `logs --timestamps --tail 50 --since <RFC 3339> --until <RFC 3339> <id>`; `Tail::All` records `--tail all`; no argv
  holds `--follow` or `compose`.
- Unit tests of lines: `2026-01-01T00:00:00.123456789Z hello` is a record with that `ts` and `msg` `hello`; `hello` is a
  record with no `ts`; a line holding byte `0xff` gets a replacement character; every record carries the reader's scope
  and service.
- Unit tests: two containers of `alpha/api` are read in number order; a sink answering `Closed` on the first record
  stops the reader and starts no second; a reader exiting 1 makes the call `Err` naming `alpha/api` and 1.
- Unit tests: a reader ended by signal 15 makes the call `Err` with 241; an unstartable `docker` makes it `Err` with 1,
  `docker cannot be started`.
- A unit test: a collected container whose label names another workspace's compose file makes `logs` exit 1 naming the
  project; no logs call is recorded and the sink receives no record.
- A unit test: an interrupt noted while the first of two readers runs stops and reaps it, starts no second, and the call
  returns with no code from the stopped reader.
- `cargo dev gate slice` exits 0.
