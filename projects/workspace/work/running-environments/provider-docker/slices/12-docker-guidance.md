---
name: docker-guidance
external: github:paul-gross/winter#479
depends-on:
  - provider-wiring
---

# Agent guidance for the docker provider

Adds the docker provider to the `setup/service-orchestration` topic, which
`epic:running-environments/service-orchestration` adds under the Setup topics of
`epic:agent-ready-operation/context-navigation`, so an agent configuring services learns what docker supports before it
starts a container. Delivers the disclosure bullet of `product:docker-port-values` under
`decision:running-environments/provider-docker/port-assignment`, the discoverability of declaration limits in
`product:docker-capability-limits` under `decision:running-environments/provider-docker/service-declaration-support`,
and the explicit platform dimensions of `engineering:docker-declaration-conformance`.

## Change

- `crates/core/topics/setup/service-orchestration.md` replaces docker's "not yet built" line with a docker section
  stating, from [configuration.md](../spec/configuration.md), [compose-calls.md](../spec/compose-calls.md),
  [lifecycle.md](../spec/lifecycle.md), and [capability-limits.md](../spec/capability-limits.md):
  - the configuration directory, the keys of `config.toml`, and one compose file per scope, with `compose_file` and one
    file for both scopes refused;
  - the project name `<prefix>-<scope>`, and that a container is the workspace's only by its compose-file label, with
    the commands that remove another's containers by hand;
  - `WSD_PORT_<NAME>` from declaration order within the feature band, so reordering services moves their ports, and the
    name and band-capacity refusals;
  - which declaration shapes are selected, covered, and reported; that `service down` keeps every volume; and that the
    startup gate waits for `--timeout`, polling every `WSD_UP_POLL_INTERVAL` seconds;
  - the prerequisites the docker checks of `winter doctor` test, and the platform dimensions of the System table.
- The topic test that `setup/service-orchestration` holds exactly one line naming each backend now checks the docker
  section in place of docker's line; process-compose and tmux keep their one-line checks.
- No production code changes.

## Acceptance

- The topic tests of `crates/core/src/topics.rs` pass: every `winter-workspace` code span of the topic parses to a
  command the build holds.
- A component test: `context setup/service-orchestration` prints the docker section, naming
  `.winter/config/service-docker/config.toml`, and no line saying this build does not yet hold docker.
- `cargo dev gate slice` exits 0.

## Out of scope

- A real Docker daemon on each supported system: the provider coverage of `epic:rust-adoption/workspace-release` under
  `decision:supported-systems`, since no test here runs a host program but git and the base utilities.
