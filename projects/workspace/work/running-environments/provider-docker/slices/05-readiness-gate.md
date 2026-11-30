---
name: readiness-gate
external: github:paul-gross/winter#472
depends-on:
  - up-action
  - status-action
---

# The native startup gate of `up`

Adds the Readiness gate of [lifecycle.md](../spec/lifecycle.md), with `Gate` of its Domain, inside every successful `up`
call. It waits for the caller's `--timeout` budget, covers every selected declared service with all its replicas, and
treats a selected service with no container as not ready, the registered deviation of
`decision:running-environments/provider-docker/readiness-coverage`; `WSD_UP_TIMEOUT` is no longer read. It reads polls
with the `parse_ps` of `status-action` and adds the native-gate column of
[observation-and-logs.md](../spec/observation-and-logs.md), State. Delivers the startup-waiting bullets of
`product:docker-health-and-logs` and `product:truthful-service-readiness`, the gate's dependency and replica coverage
under `product:docker-capability-limits`, and the coverage and timeout semantics of
`engineering:docker-observation-coverage`.

## Change

- `Gate` reads `WSD_UP_POLL_INTERVAL` from the call's `env.env`, else `call.snapshot`, as Python's `float()` reads it,
  surrounding whitespace ignored and NaN and inf accepted, 2 s when unset; any other value fails `up` with exit 1 before
  any call.
- After `compose up` exits 0 the gate polls with the readiness-poll row of compose-calls.md, Calls: `run` with stdout
  captured, Env `compose`, stdin inherited, `Group::Shared` with `call.interrupts`. A poll that cannot be started fails
  `up` with exit 1 at once, `docker cannot be started: <cause>`. The deadline `host.monotonic()` plus the budget; at
  least one poll always runs.
- The native-gate column maps a container to ready or not ready: `running` with health `healthy` or none is ready;
  `starting`, `unhealthy`, any state but `running`, and an absent service are not.
- A poll is ready when its stdout parses as ps output and every service of `C`, the selected declared services, has at
  least one container and every container of it is ready by the State table; the poll's exit code is not consulted, and
  services outside `C` are not.
- Ready: `Ok`, with one note naming the project, `C`, and that the dependencies compose started were not covered.
- Not ready with no time left: exit 1 naming the project, the timeout, `C`, and the last poll's cause: its code and
  stderr when it exited non-zero, `compose ps output could not be read`, or the first service not ready.
- Otherwise the gate sleeps `min(interval, time left)` through `host.sleep`, checking `call.interrupts.pending()` at
  most 100 ms apart; a negative or NaN wait is exit 1; a pending interrupt ends `up` as Call results gives.

## Acceptance

- Unit tests over a fake program port and the in-memory `ProviderHost` of
  `epic:running-environments/service-orchestration`, whose clock `sleep` advances: every container healthy on the first
  poll is `Ok` after one poll; `starting` then `healthy` is `Ok` after two; `exited` until the deadline is exit 1 naming
  that container; budget 0 with a first poll not ready is exit 1 after one poll.
- A unit test per row of the State table, the absent row included, checking the native gate's answer.
- Unit tests of coverage: Whole over declared `api` and `db` with only `api` listed is not ready, naming
  `db: no container`; an undeclared `cache` that is `exited` does not hold the gate; Partial `api` whose dependency `db`
  is `unhealthy` is ready; two replicas of `api`, one `starting`, are not ready.
- Unit tests: a poll exiting 1 with empty stdout until the deadline names code 1 and its stderr; `WSD_UP_POLL_INTERVAL`
  of `0.5` polls every 0.5 s; `abc` fails before `compose up` is recorded; `WSD_UP_TIMEOUT=1` changes nothing.
- A unit test: `WSD_UP_POLL_INTERVAL` of `-1`, and of `nan`, fails `up` with exit 1 after the first poll not ready, with
  `compose up` and that one poll recorded and no sleep.
- A unit test: a `docker` that cannot be started on the first poll fails `up` with exit 1 naming the cause after one
  attempt, with no sleep.
- A unit test: an interrupt noted during a sleep ends `up` with `interrupted` within 100 ms of that host's clock.
- `cargo dev gate slice` exits 0.
