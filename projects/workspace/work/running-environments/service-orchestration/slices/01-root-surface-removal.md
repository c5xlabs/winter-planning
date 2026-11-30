---
name: root-surface-removal
external: github:paul-gross/winter#412
code:
  - winter-workspace/crates/core/src/parse.rs::RootArgs
  - winter-workspace/crates/core/src/parse.rs::root_values
  - winter-workspace/crates/core/src/parse.rs::root_options
  - winter-workspace/crates/core/src/context.rs::RootOptions
  - winter-workspace/crates/core/src/groups.rs::GROUPS
  - winter-workspace/crates/core/build/discover.rs::GROUPS
---

# Remove the provider override and the `ext` group

Removes from the command surface what [provider-contract.md](../spec/provider-contract.md), System, takes away: the
`--service-orchestrator` root option, the `WINTER_SERVICE_ORCHESTRATOR` variable, the root option value that carries
them, and the `ext` group, so the root has four options and the tree three groups. Delivers the override bullet of
`product:provider-binding` under `decision:running-environments/service-orchestration/override-removal`, and the `ext`
row of System under `decision:builtin-service-providers`. It overtakes the passages System lists in command-surface.md,
runtime.md, and command-registration.md. Lands directly under
`decision:running-environments/service-orchestration/direct-landing`.

## Change

- `parse.rs` no longer declares `--service-orchestrator`: `RootArgs` and `RootOptions` lose `service_orchestrator`, and
  `root_values` reads no `WINTER_SERVICE_ORCHESTRATOR`. The option is then an unknown root option, a usage error with
  exit 2, and the variable is read by nothing.
- The tests of `process.rs` that assert the `Debug` text of `RootOptions` no longer name `service_orchestrator`.
- `GROUPS` of `groups.rs` and of `build/discover.rs` lose `ext`; a command file under `commands/ext/` fails the build as
  any other directory outside the groups does.
- `context/architecture/changes.md`, A command, names three groups, and its example of an option that takes a value is
  `--source-override -x`.
- The recorded scenario `ws-index/with-orchestrator-override` gains a `[deviation]` table naming
  `decision:running-environments/service-orchestration/override-removal`, and `expected/` holds exit 2 and no document.

## Acceptance

- Unit tests of the parser: `--service-orchestrator X ws index NAME` is a usage error naming the unknown option;
  `root_values` answers the same `RootOptions` with `WINTER_SERVICE_ORCHESTRATOR=Y` in the snapshot as without it.
- A component test through `InProcess`: `--service-orchestrator X ws index alpha` exits 2 with nothing on stdout.
- Unit tests: `groups::find("ext")` is `None`; the discovery test names `ext/new.rs` as a directory outside the groups.
- `cargo scenarios` passes every recorded scenario, `with-orchestrator-override` against its `expected/`.
- `cargo dev gate slice` exits 0.

## Out of scope

- The refusal of `[capabilities]`, `[[service]]`, and the `service_orchestrator` key: `removed-service-keys`.
- The `capabilities` command, `ext new`, `ext verify`, `service describe`, `service ext-services`, and the service
  manifest file exist in the reference tool only; the binary has none of them, so nothing here removes them.
