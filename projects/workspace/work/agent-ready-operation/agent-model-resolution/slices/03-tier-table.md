---
name: tier-table
external: github:paul-gross/winter#581
depends-on:
  - module-scaffold
code:
  - winter-workspace/crates/core/src/config_model/agents.rs::BUILT_IN_TIERS
  - winter-workspace/crates/core/src/config_model/agents.rs::model_tiers
  - winter-workspace/crates/core/src/config_model/agents.rs::agent_model_overrides
  - winter-workspace/crates/core/src/config_model.rs::WorkspaceConfig
  - winter-workspace/crates/core/src/config_model.rs::ModelTier
  - winter-workspace/crates/core/src/config_model.rs::build
  - winter-workspace/crates/core/src/config_load.rs::build_workspace
---

# Declared tiers and overrides keep their source, and the tier table lays them over the built-in cells

Changes what the configuration load keeps for `[model_tiers]` and `[agent_model_overrides]`, and adds the effective tier
table every resolution reads. Builds [tier-table.md](../spec/tier-table.md) entire: Domain, Built-in cells, and Building
the table, with the load flow it changes in the delivered
[discovery-and-loading.md](../../../../delivered/parallel-workspaces/workspace-configuration/spec/discovery-and-loading.md).
Delivers the tier-mapping and configuration-merging bullets of `product:model-precedence` and the tier-cell attribution
of `engineering:attributed-resolution`, under `decision:agent-ready-operation/agent-model-resolution/default-catalog`,
whose two refreshed OpenCode cells are a registered deviation, and
`decision:agent-ready-operation/agent-model-resolution/resolution-failures`, whose load refusals stay as they are. The
open question of tier-table.md, confirming the two refreshed identifiers before the binary ships them, stands; this
slice ships the decision's values.

## Change

- `WorkspaceConfig.model_tiers` becomes `Vec<DeclaredTier>` and `agent_model_overrides` becomes `Vec<DeclaredOverride>`,
  each entry with the file it came from; `ModelTier` is removed, and `lib.rs` re-exports `DeclaredTier` and
  `DeclaredOverride` in its place.
- `config_model::origins` reads the keys of the local file's two tables, and `config_model::build` takes them beside the
  merged table. `config_load::build_workspace` calls `origins` before the merge consumes the local table, as
  tier-table.md gives the load flow, so `load` and `reload` both attribute sources.
- The load's `UnknownTier` check of a Tier-form override reads the built-in labels and the declared ones. Every
  `ModelTierFault` and `AgentOverrideFault` refusal, and the order the load meets them in, is unchanged; a `model_tiers`
  that is not a table still reads as absent with no message.
- `BUILT_IN_TIERS` becomes `pub(crate)` and holds the cells of tier-table.md, Built-in cells: the fable OpenCode cell is
  `anthropic/claude-fable-5-2` and the haiku OpenCode cell `anthropic/claude-haiku-5-5`.
- `agent_models/tiers.rs` holds `SourcedValue`, `ModelLayer`, `TierCell`, and `TierTable` with `build`, `labels`,
  `contains`, and `cell`, as tier-table.md, Building the table, gives them; `lib.rs` re-exports them on the `tiers`
  line.

## Acceptance

- A unit test asserts the twelve built-in cells against the literal values of tier-table.md, Built-in cells.
- A unit test: `TierTable::build` of no declared tier has the four built-in labels, and every cell has the built-in id
  as `code_default` and `effective`, no `tier_override`, and the layer `CodeDefault`.
- A unit test: a declared `haiku` naming `codex` alone gives the codex cell the declared id as `effective`, the built-in
  id as `code_default`, a `tier_override` with the declared id and its source, and the layer `TierOverride`; its claude
  and opencode cells stay `CodeDefault`.
- A unit test: a custom label naming `claude` alone has a claude cell with no `code_default` and the layer
  `TierOverride`, and no codex or opencode cell; `contains` answers true for it and false for an undeclared label.
- A unit test: `labels` lists the built-in and the declared labels sorted by code point, an uppercase label before a
  lowercase one.
- Unit tests of the source: a label the local file declares is `Local`, one only the shared file declares is `Shared`; a
  local `[model_tiers.haiku]` naming `codex` alone over a shared one naming `opencode` leaves the opencode cell the
  built-in `CodeDefault`; an override's source follows the same rule per agent key; a local `model_tiers = "x"` gives no
  origins and no error.
- A unit test: a `[model_tiers]` cell of white space alone is a valid cell and is `effective` as written.
- The existing refusal tests of `config_model/agents.rs` and `config_load.rs` pass with only the type of the kept values
  changed.
- `cargo dev gate full` exits 0, the recorded `ws-index` model-tier and agent-override scenarios replaying unchanged.

## Out of scope

- Resolving an agent's model against the table: `cell-resolution`.
- The `winter agents` tables built from it: `agents-command`.
