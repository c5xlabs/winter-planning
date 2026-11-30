---
name: provider-wiring
external: github:paul-gross/winter#478
depends-on:
  - readiness-gate
  - project-ownership
  - logs-follow
  - doctor-checks
---

# Adding the docker provider to the built-in set

The closing step of `decision:running-environments/service-orchestration/provider-landing`: `builtin()` of
[provider-contract.md](../../service-orchestration/spec/provider-contract.md), Provider set, gains
`Box::new(Docker::default())` as its first entry, so Activation makes the provider active when
`<root>/.winter/config/service-docker/config.toml` exists and every `service` command and the dispatch reach it, one
`Docker` per command. Proves the provider end to end through the `service` commands against a stub `docker`, covering
the Declaration shapes of [capability-limits.md](../spec/capability-limits.md) and the Destroy path of
[lifecycle.md](../spec/lifecycle.md). Delivers the no-Python bullet of `product:docker-compose-scopes`, and
command-level evidence of every requirement the earlier slices delivered through `ServiceProvider`.

## Change

- `builtin()` answers `Docker` first; no action answers the not-built failure any longer.
- Component tests in `crates/core/tests/service_docker.rs` through `InProcess`, each over an isolated tree whose
  `bin/docker` is a stub shell script that records its argv and environment under `calls/` and answers the output a test
  gives it per subcommand
  ([test-harness.md](../../../../delivered/parallel-workspaces/component-runtime/spec/test-harness.md), The isolated
  tree).
- No other production code changes.

## Acceptance

- `service catalog` of `db` at scope `workspace` and `api` and `web` at the default scope lists `workspace/db`, `*/api`,
  and `*/web`, exit 0, and the stub records no call; with `compose_file` set, `service catalog` leaves the provider out
  with one warning, exit 0, and `service status` exits 1 naming the file with no call recorded.
- One test per row of Declaration shapes: a declared service in the compose file is started by `service up alpha`,
  removed by `service down alpha`, and reported by `service status --json`; a declared service the file lacks makes
  `service up alpha/web` exit with the stub's code and is reported `stopped`; an undeclared service is reported after
  the declared ones with one warning and never matched by `alpha/<name>`; two replicas give two status entries; a scope
  with no service and no compose file makes `up` and `down` exit 0 with no docker call.
- `service up alpha` passes `COMPOSE_PROJECT_NAME`, the `WSD_PORT_*` values, and no stale `WINTER_ENV` of the caller;
  the stub's output reaches stderr, and stdout holds only the command's own result.
- `service up alpha --timeout 1` exits 1 naming the timeout while the stub's `ps` answers `starting`, and 0 when it
  answers `healthy`.
- `service down alpha`, the call the dispatch makes for `ws destroy alpha`, records
  `compose -p winter-alpha -f <F>
  down` and no `-v`, and exits 0 when run twice; `service down alpha/api alpha/db`
  records two partial stops and no whole `down`.
- A container labelled with another workspace's compose file makes `service down alpha` exit 1 naming the project with
  no `down` recorded, and `service status --json alpha` print no docker service.
- `service restart alpha/api` and `service logs alpha/api` record the containers call and then `restart <id>` and
  `logs … <id>`, with no compose `-f` and no `COMPOSE_PROJECT_NAME`, `WSD_PORT_*`, or managed variable in their
  environment; `service restart */api` and `service logs */api` exit 1 with no call.
- `service logs alpha/api alpha/db --follow`, with the stub printing a line every 50 ms, under a stdout writer that
  accepts both services' first lines and then fails with `BrokenPipe`, ends with `Termination::BrokenPipe`; under
  testing.md's exception for `stream_until`'s stop kill, each stub holds a FIFO of the tree open for writing, and the
  test reads end of file on it after the command returns.
- `cargo dev gate full` exits 0.

## Out of scope

- The docker checks reached through `winter doctor`: `epic:agent-ready-operation/workspace-diagnostics`.
- The service stop of `ws destroy` as a command: `epic:running-environments/resource-provisioning`.
- Routing beside a second active provider: the dispatch's, proved by `epic:running-environments/service-orchestration`.
