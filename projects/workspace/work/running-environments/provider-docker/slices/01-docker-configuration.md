---
name: docker-configuration
external: github:paul-gross/winter#468
depends-on:
  - epic:running-environments/service-orchestration
---

# The docker provider and its configuration

Adds `crates/core/src/services/docker.rs` with the Domain of [configuration.md](../spec/configuration.md): `Docker`,
`DockerConfig` as far as `load` and `declared` read it, and `ConfigFault`, the `load` of config.toml, Load failure, and
Declared services. `Docker` implements `ServiceProvider` of
[provider-contract.md](../../service-orchestration/spec/provider-contract.md), Domain, and is re-exported by name from
`lib.rs`; no command reaches it until `provider-wiring` adds it to `builtin()`. Delivers the configuration bullets of
`product:docker-compose-scopes` (relative paths, scope-pure compose files, obsolete keys diagnosed the same way by every
action), the catalog bullet of `product:docker-capability-limits`, the load checks of
`decision:running-environments/provider-docker/port-assignment`, and the unknown-key warning of
`engineering:docker-declaration-conformance`; the SameComposeFile and unknown-key deviations of
`decision:running-environments/provider-docker/reference-corrections` land here. Shaped by
`decision:running-environments/service-orchestration/provider-landing`; `ScopeKind`, `services`, `compose_file`, and
`project_prefix` land with their first reader, `up-action`.

## Change

- `services.rs` declares `docker`; `docker.rs` holds `pub struct Docker`, `Default`, with its
  `OnceLock<Result<DockerConfig, ConfigFault>>`, so the first action on a value loads and every later one, on any
  thread, reuses the result, `Ok` or `Err`; `lib.rs` re-exports `Docker` by name.
- `load` reads `config.toml` through `call.files` and nothing else, not `config.local.toml`, and applies the checks of
  configuration.md, config.toml, in their order, with `call.ports_per_env` for `BandCapacity`.
- A relative compose file path is joined to the configuration directory, never to the binary's working directory, and
  every path is then cleaned lexically as Go's `filepath.Clean` does; no link is resolved.
- `environment_compose_file` and `workspace_compose_file` read `false`, `0`, `0.0`, `[]`, and `{}` as absent; the
  SameComposeFile check reads both fields. `project_prefix` is a known key, never warned, and not yet read.
- Each key the table does not define, top-level or in a `[[service]]` table, writes one warning on stderr naming the key
  and the file, and is otherwise ignored.
- `backend` answers `Backend::Docker`; `declared` answers the workspace services, then the env services, each in
  declaration order, and starts no process; `env_state` answers no path.
- Any `ConfigFault` is `ProviderFailure { exit: 1, message: "<path>: <fault>" }` from `declared`, and from every other
  action before any docker call.
- After the load, until their slices build them, `up`, `down`, `status`, `restart`, and `logs` answer
  `ProviderFailure { exit: 1 }` naming the action, and `doctor` answers no check.
- `context/architecture/structure.md` of `winter-workspace` gains the row of `services/docker.rs`.

## Acceptance

- Unit tests of `load` over an in-memory `ReadFiles`, one per `ConfigFault` variant: each answers that variant, and its
  message names the file.
- Unit tests of the port checks: feature services `api` and `my-db` fail `PortName` on `my-db`; `api` and `API` fail
  `PortNameCollision` naming both; with `ports_per_env` 2, a third feature service fails `BandCapacity` at position 2; a
  workspace service named `my-db` passes.
- Unit tests of paths: `environment_compose_file = "compose/../env.yml"` resolves to `<config dir>/env.yml`, and
  `"./a//b/"` to `<config dir>/a/b`; an absolute path is kept, cleaned; both files resolving to one path fail
  `SameComposeFile`.
- Unit tests of falsy values: `environment_compose_file = 0` and `= []` are `None`; `environment_compose_file = 7` is
  `NotString`; `project_prefix = "app"` writes no warning.
- A unit test: a top-level `colour` key and a `[[service]]` key `ports` each write one warning naming the key and the
  file, and the load succeeds.
- A unit test: two `status` calls on two threads through one `Docker` read the file once; a second `Docker::default()`
  reads it again.
- `cargo dev gate slice` exits 0.
