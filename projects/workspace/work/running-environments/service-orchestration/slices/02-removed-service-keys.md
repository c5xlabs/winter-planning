---
name: removed-service-keys
code:
  - winter-workspace/crates/core/src/config_model/settings.rs::removed_keys
  - winter-workspace/crates/core/src/config_model/settings.rs::capabilities
  - winter-workspace/crates/core/src/config_model/settings.rs::service
  - winter-workspace/crates/core/src/config_model.rs::WorkspaceConfig
  - winter-workspace/crates/core/src/termination.rs::MergedTable
  - winter-workspace/crates/core/src/termination.rs::RemovedKey
---

# Refuse `[capabilities]` and a declared `[[service]]` at load

Adds the load half of [provider-contract.md](../spec/provider-contract.md), Activation: a workspace configuration that
sets `capabilities`, an empty table included, or a `service` other than an empty array, is refused as a removed key, the
way configuration-model.md, Removed keys, refuses `service_orchestrator`; each message names the providers' own
configuration files, and the `service_orchestrator` message names them in place of `[capabilities]`. Delivers the
`[capabilities]` bullet of `product:provider-binding` and the `[[service]]` passage of `epic.md`, Left for later, under
`decision:builtin-service-providers` and `decision:running-environments/service-orchestration/provider-activation`. It
overtakes the passages of configuration-model.md that System lists. Lands directly under
`decision:running-environments/service-orchestration/direct-landing`.

## Change

- `RemovedKey` gains a variant for `capabilities` and one for `service`; `removed_keys` refuses each, in the shared and
  the local file alike, as `ConfigError::RemovedKey`. A `service` that is absent or an empty array is accepted; any
  other value, an array of tables with an entry or a value of another type such as `service = "none"`, is refused, a
  registered deviation under `decision:builtin-service-providers` (Activation), since the reference read such a value as
  no entry.
- The messages of `ServiceOrchestrator` and `capabilities` name `.winter/config/service-<backend>/config.toml` as the
  replacement; the `[[service]]` message names the same files as where services are declared.
- `WorkspaceConfig` loses `capabilities` and `service`; `settings::capabilities`, `settings::service`, and
  `MergedTable::Capabilities` go, with the merge and overlay rows of `capabilities`.
- `ws-index/capabilities-is-string` gains a `[deviation]` table naming `decision:builtin-service-providers`, its
  `expected/` holding exit 1 and no document. `ws-index/wrong-types-fall-back`, whose subject is the fallback of other
  keys, is re-recorded from the reference tool without its `[capabilities]` table and its `service = "none"`.
- A new recorded scenario `ws-index/service-not-array`, `service = "none"` and `ws index two --json`, whose
  `[deviation]` table names `decision:builtin-service-providers` and whose `expected/` holds exit 1 and no document.

## Acceptance

- Unit tests of `removed_keys`: `[capabilities]`, `[capabilities] service = "tmux"`, `capabilities = "x"`, and
  `[[service]] name = "api"`, `service = "none"`, and `service = 7` are each refused naming the key; an empty
  `service = []` and no key pass.
- Unit tests of the messages: the `service_orchestrator`, `capabilities`, and `[[service]]` texts each name
  `.winter/config/service-<backend>/config.toml`, and none names `[capabilities]` as a replacement.
- Component tests through `InProcess`: `ws index alpha` over a workspace whose local file alone sets `[capabilities]`
  exits 1 with the removed-key diagnostic and no stdout.
- `cargo scenarios` passes every recorded scenario, `capabilities-is-string` and `service-not-array` against their
  `expected/`.
- `cargo dev gate slice` exits 0.

## Out of scope

- The refusal of a provider configuration under the old `winter-service-<backend>/` directory, which is a `service`
  command's, not the load's: `activation`.
