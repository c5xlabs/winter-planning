---
name: project-ownership
external: github:paul-gross/winter#473
depends-on:
  - down-action
  - status-action
---

# Refusing a compose project another workspace owns

Adds the Ownership check of [compose-calls.md](../spec/compose-calls.md), Ownership, with `Ownership` of its Domain and
the project-check row of its Calls, to `up`, `down`, and `status`: once per call, after the scope preconditions and
before any effect or report, a project holding any container whose `com.docker.compose.project.config_files` label,
split at `,`, lacks the scope's cleaned compose file as an identical string is refused. Delivers
`decision:running-environments/provider-docker/project-ownership`, a registered deviation, under
`engineering:docker-resource-ownership` and `product:precise-service-selection`.

## Change

- The project check runs `ps --all --no-trunc --filter label=com.docker.compose.project=P` with the `config_files` label
  format, captured, Env `compose`, null stdin, `Group::Inherit`, and reads each non-empty line as one JSON string, `""`
  for an absent label; a line that does not read so is exit 1 naming the call and the project.
- `Owned` when every container's label holds `F` or there is none; otherwise `Foreign`: exit 1 naming the project, the
  foreign label, and `F`, and saying the containers can be removed by hand with `docker compose -p <project> down` or
  `docker rm -f <id>…`; Winter runs neither.
- `up` makes no start, `down` stops nothing, and `status` reports no service on `Foreign`; a failed check is its call's
  failure. The readiness gate polls after the check and checks nothing again.

## Acceptance

- Unit tests of the label: no line is `Owned`; `F` alone, and `F` beside another file, are `Owned`; `""`, the path under
  the old `.winter/config/winter-service-docker/` directory, and `F` with a trailing `/` are `Foreign`; `not json` is
  the failed check naming the project.
- Unit tests over a recording program port: on `Foreign`, `up`, `down`, and `status` each record the project check and
  no later call; the check runs after `NoComposeFile` is answered, so a scope without a file records no call.
- A unit test: the `Foreign` message names the project, the label, `F`, and both removal commands.
- `cargo dev gate slice` exits 0.
