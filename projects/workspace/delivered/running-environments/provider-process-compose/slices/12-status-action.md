---
name: status-action
external: github:paul-gross/winter#492
depends-on:
  - declaration-loader
  - socket-and-lock
  - supervisor-calls
---

# `status`: the status document of a scope

Adds the provider's `status` of [observation-and-logs.md](../spec/observation-and-logs.md), Status: the mapping of the
supervisor's processes onto the common `EnvStatus` of
[provider-contract.md](../../../../delivered/running-environments/service-orchestration/spec/provider-contract.md),
Provider results, with Port base, Ports, and the time normalization. `ServiceProvider::status` calls it. Delivers the
known/unknown mapping and stale-endpoint bullets of `product:process-compose-observation`, the inspection bullet of
`product:process-compose-instances`, and the status half of `engineering:process-compose-observation-fidelity`, under
`decision:running-environments/provider-process-compose/reference-corrections`, which registers that a stale instance
fails and that a computed port outside 1..=65535 is left out.

## Change

- `status::status(call, target, env)`: the presence check; the declarations load; `inspect`, whose list call carries
  `CallEnvironment::Launch(env)` ([instances.md](../spec/instances.md), Supervisor calls). `Absent` reports every
  declared service stopped; `Stale` is `Unreachable`; `Malformed` is `PcFailure::Malformed`.
- One `EnvStatus` with `env` and `session` the scope name and `port_base` from the call's env,
  `WINTER_WORKSPACE_PORT_BASE` for the workspace and `WINTER_PORT_BASE` otherwise. Services are the declared ones, then
  the undeclared processes in list order, each kept when `<scope>/<name>` matches the target segment-wise.
- Each field follows the status table: `state`, `health`, `ports`, `handle` (the pid when not 0), `log_path`, and
  `since`. A probed process disabled or stopped is `unhealthy`.
- `status::parse_time` reads an ISO 8601 date-time as `datetime.fromisoformat` does, the fraction cut or padded to 6
  digits, UTC when no offset is given; unparseable or before 2000 is none. `since` is normalized to
  `%Y-%m-%dT%H:%M:%S.%6fZ`.
- `status` takes no lock, writes no file, and creates no directory. `PcFailure` gains `Unreachable`, saying
  `winter service up` or `down` recovers the scope, and `Declarations` and `Malformed` where it lacks them, with
  `Declarations`' payloads `pub` and re-exported as `fresh-start` gives them.

## Acceptance

- Unit tests through `ServiceProvider` with a scripted list: `Running` with `Ready` is running and healthy; `Completed`
  with a probe is stopped and unhealthy; `Pending` is unknown; a declared service with no process is stopped, unknown,
  with no handle; an undeclared process is listed after the declared ones with `ports` `[]`.
- A unit test with a recording program port: the list call of `status` carries the launch environment's values, and a
  stale `WINTER_ENV` of the snapshot is replaced by the scope's.
- Unit tests of Ports: `Literal(8080)`; `WINTER_PORT_BASE + 5` with base 4000 is `[4005]`; with base 65535 it is `[]`;
  no base is `[]`.
- Unit tests of `parse_time`: `2026-01-01T00:00:00.1234567+02:00` normalizes to `2025-12-31T22:00:00.123456Z`; a value
  without an offset is UTC; `1999-12-31T00:00:00` and `x` are none.
- Unit tests: a stale instance is `Unreachable` naming the scope and socket; a scope whose root is missing reads as
  `Absent` and creates nothing.
- `cargo dev gate slice` exits 0.
