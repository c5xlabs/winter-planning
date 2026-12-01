# Tier table

The effective tier table every model resolution reads: the built-in cells, `[model_tiers]` laid over them, and the file
each configured value came from. How `[model_tiers]` and `[agent_model_overrides]` are read, merged one level, and
refused at load is the
[configuration model](../../../../delivered/parallel-workspaces/workspace-configuration/spec/configuration-model.md)'s
(Layering, Value types, `ModelTierFault`, `AgentOverrideFault`) and its load flow is
[discovery-and-loading.md](../../../../delivered/parallel-workspaces/workspace-configuration/spec/discovery-and-loading.md)'s;
this leaf changes only what the load keeps. `agent_models` depends on `config_model`, never the reverse. Reference
locations are paths under `tools/winter-cli/src/winter_cli/` of `winter-workspace` at `b57b020`.

## Domain

```rust
// crates/core/src/agent_models/tiers.rs — product:model-precedence, engineering:attributed-resolution
pub struct SourcedValue { pub value: String, pub source: ConfigFileName }   // ConfigFileName: configuration model

pub enum ModelLayer { CodeDefault, TierOverride, HarnessBlock, AgentOverride }
// "code_default" < "tier_override" < "harness_block" < "agent_override", lowest to highest precedence

pub struct TierCell {
    pub code_default: Option<String>,          // the built-in id; None for a custom label
    pub tier_override: Option<SourcedValue>,   // the [model_tiers] id for this cell
    pub effective: String,                     // tier_override's value when set, else code_default's
    pub effective_layer: ModelLayer,           // TierOverride or CodeDefault
}

// label -> vendor -> cell. A (label, vendor) with no cell is unmapped: a custom label that names fewer than three
// vendors. No cell is synthesized for it.
pub struct TierTable { /* … */ }
impl TierTable {
    pub fn build(declared: &[DeclaredTier]) -> TierTable;   // reads config_model::BUILT_IN_TIERS
    pub fn labels(&self) -> Vec<&str>;                      // sorted by code point
    pub fn contains(&self, label: &str) -> bool;
    pub fn cell(&self, label: &str, vendor: Vendor) -> Option<&TierCell>;
}
```

Every `pub` item of this Domain is `pub` inside its private module and re-exported by name from `lib.rs`, each module's
names on a `pub use` line of its own (`context/architecture/changes.md`, A domain module), so an entry is reachable, and
passes the gate, before the first reader in the library calls it. `DeclaredTier` and `DeclaredOverride`, below, take
`ModelTier`'s place among the `config_model` names `lib.rs` re-exports.

The configuration model keeps what was declared, with its source, instead of the merged cells. The built-in cells stay
in `config_model/agents.rs`, refreshed below, and the load's `UnknownTier` check keeps reading the built-in labels and
the declared ones there, so it needs no `agent_models` type. Load validation and its refusals are unchanged.

```rust
// crates/core/src/config_model.rs, config_model/agents.rs — changed by this epic
pub model_tiers: Vec<DeclaredTier>,                  // was Vec<ModelTier>, the merged cells
pub agent_model_overrides: Vec<DeclaredOverride>,    // was Vec<(String, AgentOverride)>

pub struct DeclaredTier { pub label: String, pub cells: Vec<(Vendor, String)>, pub source: ConfigFileName }
pub struct DeclaredOverride { pub agent: String, pub value: AgentOverride, pub source: ConfigFileName }
// AgentOverride, Vendor, VendorModel: unchanged

// The keys the local file's two tables hold before the merge: the one input the merged table cannot answer.
pub(crate) struct Origins { pub model_tiers: Vec<String>, pub agent_model_overrides: Vec<String> }
pub(crate) fn origins(local: &Table) -> Origins;     // a table's keys; absent or not a table -> none
pub(crate) fn build(merged: &Table, origins: &Origins) -> Result<WorkspaceConfig, ConfigError>;   // was build(merged)
```

```text
# discovery-and-loading.md, the load — changed by this epic
    origins = config_model::origins(&local)                       # before the merge, which consumes local
    merged  = config_merge::merge(shared, local)?
    config  = config_model::build(&merged, &origins)?            # each DeclaredTier and DeclaredOverride's source
```

## Data

### Built-in cells

```rust
// crates/core/src/config_model/agents.rs — decision:agent-ready-operation/agent-model-resolution/default-catalog
// claude, codex, opencode; label order is the "Code defaults" table's (agents-command.md)
pub(crate) const BUILT_IN_TIERS: [(&str, [&str; 3]); 4] = [
    ("fable",  ["fable",  "gpt-6-astra",   "anthropic/claude-fable-5-2"]),   // registered deviation: reference 5-1
    ("opus",   ["opus",   "gpt-6.1-sol",   "anthropic/claude-opus-5-5"]),
    ("sonnet", ["sonnet", "gpt-6.1-terra", "anthropic/claude-sonnet-5-5"]),
    ("haiku",  ["haiku",  "gpt-6-luna",    "anthropic/claude-haiku-5-5"]),   // registered deviation: reference 4-5
];
// The delivered configuration model's built-in table holds the reference values and stays frozen; these cells
// supersede it (reference: modules/workspace/agent_transform/model_tiers.py:60-82)
```

### Building the table

```text
# reference: modules/workspace/agent_transform/model_tiers.py:141-188; config/workspace.py:308-321,584-602
labels        every built-in label, then every declared label
cell(l, v)    declared(l, v) set   -> code_default builtin(l, v) or None, tier_override { declared(l, v), source(l) },
                                      effective the declared id, layer TierOverride
              else builtin(l, v)   -> code_default builtin(l, v), tier_override None, effective it, layer CodeDefault
              else                 -> no cell
source(l)     Local when origins.model_tiers holds l, else Shared
              # the one-level merge replaces a shared label wholesale, so a local [model_tiers.haiku] that names codex
              # alone drops a shared haiku.opencode remap; the built-in opencode cell then applies
source of an  the same rule over origins.agent_model_overrides, per agent key
override
```

A model id made only of white space is a valid `[model_tiers]` cell (configuration model). No cell is checked against a
vendor catalog (`product:model-precedence`).

## Open questions

- The two refreshed OpenCode identifiers, `anthropic/claude-fable-5-2` and `anthropic/claude-haiku-5-5`, are confirmed
  against `opencode models` before the binary ships them; until then they are the default-catalog decision's values.
