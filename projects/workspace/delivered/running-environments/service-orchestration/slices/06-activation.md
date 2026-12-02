---
name: activation
external: github:paul-gross/winter#417
depends-on:
  - provider-interface
---

# Which providers are active, and the one read of their catalog

Adds `DispatchPorts`, `DispatchError`, `active`, `ProviderIndex`, `IndexEntry`, `ReadDeclared`, and `declared_index` of
[provider-contract.md](../spec/provider-contract.md), Dispatch, Provider set, and Ownership: the Activation flow over
`ports.providers`, and the per-command index every later caller is handed. A provider is active exactly when
`<root>/.winter/config/service-<backend>/config.toml` exists, in the fixed order docker, process-compose, tmux, and a
configuration left under the old `winter-service-<backend>/` directory is refused naming both paths. Delivers the
activation, order, and old-layout bullets of `product:provider-binding`, and the catalog-read half of
`product:service-declaration-continuity`, under `decision:builtin-service-providers` and
`decision:running-environments/service-orchestration/provider-activation`.

## Change

- `services/dispatch.rs` holds `DispatchPorts` and `DispatchError` with its `RemovedLayout` variant; `ownership` adds
  `Collision`, its first constructor.
- `services.rs` gains `active`: for each `Backend` in provider order, whether or not `ports.providers` holds its
  implementation, `winter-service-<backend>/config.toml` existing while `service-<backend>/config.toml` does not is
  `DispatchError::RemovedLayout` naming both paths, and no provider is called; otherwise the providers of
  `ports.providers` whose configuration exists, in provider order whatever order the list gives them.
- A `config.local.toml` beside a missing `config.toml` activates nothing. No option, variable, or configuration key is
  read.
- `services.rs` gains the index: `declared_index` builds one entry per active provider, in order; under
  `ReadDeclared::Always`, or under `WhenSeveral` with two or more active, it calls each `declared` once and keeps the
  answer, and a failure writes one warning on stderr naming the provider and the cause; under `WhenSeveral` with one
  active provider no `declared` is called and the entry's `declared` is `None`.
- `DispatchError`'s text names the backend and both paths for `RemovedLayout`, and says to move the directory.
- `lib.rs` gains `pub use services::{ProviderIndex, IndexEntry, ReadDeclared, active, declared_index};` and
  `pub use services::dispatch::{DispatchPorts, DispatchError};`, permanent, as Domain, Visibility, gives.
- `context/architecture/structure.md` gains the row of `services/dispatch`, and what it may call.

## Acceptance

- Unit tests over an in-memory file port and test implementations of the three backends: no configuration answers an
  empty list; `service-tmux/config.toml` alone answers tmux; all three, created in the order tmux, docker,
  process-compose, answer docker, process-compose, tmux; a `ports.providers` listing them in reverse answers the same.
- Unit tests: `winter-service-docker/config.toml` alone is `RemovedLayout` for docker with both paths, and no test
  implementation records a call; with `service-docker/config.toml` beside it, docker is active and no error is answered.
- A unit test: `service-tmux/config.local.toml` alone activates nothing.
- A unit test: `service-docker/config.toml` with no docker implementation in `ports.providers` answers an empty list,
  and the old layout of that backend is still `RemovedLayout`.
- Unit tests of `declared_index`: one active provider under `WhenSeveral` records no `declared` call and its entry is
  `None`; under `Always` it records one call and keeps the answer; two providers under `WhenSeveral` each record one
  call; a failing `declared` is kept as its `ProviderFailure` and writes exactly one warning naming the provider.
- `cargo dev gate slice` exits 0.

## Out of scope

- The diagnostic and exit each command gives for `RemovedLayout` and for no active provider: the command slices,
  `service-status-command` first.
- Collisions and ownership routing: `ownership`.
