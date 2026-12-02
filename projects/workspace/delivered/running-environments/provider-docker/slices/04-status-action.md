---
name: status-action
external: github:paul-gross/winter#471
depends-on:
  - up-action
---

# `status` of a docker scope, and reading `compose ps`

Builds `status` of [observation-and-logs.md](../spec/observation-and-logs.md), Status, with the `PsContainer`,
`PsOutput`, and `parse_ps` of its Domain, its ps output, and the `state` and `health` columns of its State table; the
native-gate column is `readiness-gate`'s. Output that cannot be parsed, a failed `ps`, `NoPrefix`, and `NoComposeFile`
are each a failed observation, not a stopped or empty document with exit 0, the registered deviations of
`decision:running-environments/provider-docker/reference-corrections`; every replica is its own entry and an undeclared
service is reported with a warning, under `decision:running-environments/provider-docker/service-declaration-support`.
Delivers the state and failed-observation bullets of `product:docker-health-and-logs`, the published-port bullet of
`product:docker-port-values`, the replica and backend-only bullet of `product:docker-capability-limits`, and the parse
half of `engineering:docker-observation-coverage`.

## Change

- `parse_ps` answers `Containers([])` for trimmed-empty stdout; a JSON array's objects when stdout starts with `[` and
  parses as one, a non-object item skipped; otherwise one container per JSON-object line, any other line skipped with
  one warning per call; `Malformed` when no line read as a container.
- A container reads `Service`, `Name`, `ID`, `State`, `Health` as a string or `{"Status": …}`, `StartedAt`, and the
  `PublishedPort` values above 0 of `Publishers`, first-seen order, each once.
- The State table maps a container to `state` and `health`.
- `status(call, target, env)`: after the load, `Empty` is `Ok` with one `EnvStatus` holding no service; `NoPrefix`,
  `NoComposeFile`, or `ComposeFileMissing` is exit 1 naming which; then the status call of compose-calls.md, Calls,
  `run` with stdout captured, stdin inherited, `Group::Shared` with `call.interrupts`, and the compose environment whose
  base is `WINTER_WORKSPACE_PORT_BASE` for the workspace scope; a non-zero exit is its code and stderr; `Malformed` is
  exit 1, `compose ps output could not be read`.
- The document: `port_base` `WINTER_PORT_BASE`, or `WINTER_WORKSPACE_PORT_BASE` for the workspace scope, as an integer,
  else `None`; the declared services in declaration order, then each undeclared `Service` in first-seen order, kept when
  the target's service segment is absent or matches as a glob; one entry per container in ps order, `ports` the
  published ports, `handle` `Name`, else `ID`, `since` `StartedAt`; one absent entry, `stopped` and `unknown`, for a
  declared service with no container. Each kept undeclared service writes one warning naming it and the project.

## Acceptance

- Unit tests of `parse_ps`: `""` and `[]` are `Containers([])`; a two-object array and the same objects on two lines
  answer the same; one object line beside a `warning:` line answers the object with one warning; `not json` alone is
  `Malformed`; `Publishers` with `PublishedPort` 0, 8080 twice, and 5432 read `[8080, 5432]`.
- A unit test per row of the State table, the absent row included, checking `state` and `health`.
- Unit tests over a recording program port: two replicas of `api`, one `db`, and an undeclared `cache` answer `api`
  twice, then `db`, then `cache` with one warning; target `alpha/a*` keeps only `api`; a status call exiting 1 with
  stderr `Cannot connect to the Docker daemon` is `Err` 1 with that text; `Empty` records no call; the status call
  carries stdin inherited and `Group::Shared` with the call's interrupts.
- Unit tests over a recording program port, from the registered deviations of
  `decision:running-environments/provider-docker/reference-corrections`: `NoComposeFile` is `Err` with exit 1 naming it,
  and no docker call is recorded; `NoPrefix` the same; a status call exiting 0 with stdout `not json` is `Err` with exit
  1, `compose ps output could not be read`, and no document.
- Unit tests of the document: `port_base` is 4020 from `WINTER_PORT_BASE=4020` and `None` from `WINTER_PORT_BASE=x`; for
  the workspace scope it is 4000 from `WINTER_WORKSPACE_PORT_BASE=4000`; a container with no `Name` has its `ID` as
  `handle`, and one with neither has `None`.
- `cargo dev gate slice` exits 0.
