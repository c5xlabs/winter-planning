---
name: doctor-checks
external: github:paul-gross/winter#477
depends-on:
  - docker-configuration
---

# The docker checks of `winter doctor`

Builds `doctor` of [capability-limits.md](../spec/capability-limits.md), Doctor, with the daemon-check and compose-check
rows of [compose-calls.md](../spec/compose-calls.md), Calls: `docker info` and `docker compose version`, both run, the
daemon first, starting no container, reading no configuration, and signalling nothing. Delivers the prerequisite bullet
of `product:docker-compose-scopes` and the discoverability bullet of `product:docker-capability-limits`, under
`ServiceProvider::doctor` and the Doctor of
[provider-contract.md](../../service-orchestration/spec/provider-contract.md).

## Change

- Both calls are captured, Env `none`, null stdin, `Group::Inherit`.
- `doctor(call)` answers `docker daemon`, then `docker compose v2`, each `Pass` when its call exits 0, else `Fail`
  naming the first line of stderr, else of stdout, or the start error's cause, with its remediation; no check answers
  `Warn`.
- The `docker compose v2` pass message is the call's stdout, trimmed.

## Acceptance

- Unit tests over a fake program port: both calls exiting 0 answer two `Pass` checks in order, the compose message the
  trimmed version line; `docker info` exiting 1 with stderr `permission denied` answers `Fail` naming that line with the
  socket-permission remediation, and the compose check still runs.
- A unit test: an unstartable `docker` fails both checks, each naming the cause, the compose one with the install
  remediation.
- A unit test: the program port records exactly the two calls, and the file port no read.
- `cargo dev gate slice` exits 0.

## Out of scope

- The `winter doctor` command that prints these checks: `epic:agent-ready-operation/workspace-diagnostics`.
