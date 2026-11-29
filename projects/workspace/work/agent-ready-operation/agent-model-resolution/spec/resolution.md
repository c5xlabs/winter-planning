# Resolution

One agent's model and effort for one harness, with every layer that contributed, and the check of overrides that name no
agent. `resolve` is called by `native::project` (for `ws init`'s `project_agents`), by `matrix::build` (for
`winter agents`), and by the drift inspection of `epic:agent-ready-operation/harness-projection`; `override_layer` by
`resolve` and by `matrix::build`, for an override that names no installed agent. Nothing else resolves a model. The tier
table is [tier-table.md](./tier-table.md), the agent [canonical-agent.md](./canonical-agent.md), and the
`[agent_model_overrides]` forms the
[configuration model](../../../../delivered/parallel-workspaces/workspace-configuration/spec/configuration-model.md)'s.
Reference locations are paths under `tools/winter-cli/src/winter_cli/` of `winter-workspace` at `b57b020`.

## Domain

```rust
// crates/core/src/agent_models/resolve.rs — engineering:attributed-resolution, engineering:override-kinds
pub struct OverrideModel {
    pub value: String,                 // the concrete id: for the Tier form, the id the label resolves to here
    pub tier: Option<String>,          // the label of the Tier form; None for a vendor id or profile
    pub source: ConfigFileName,
}

// Every layer that does not apply is None rather than absent; effective names the winner.
pub struct ModelResolution {
    pub declared_tier: String,
    pub code_default: Option<String>,
    pub tier_override: Option<SourcedValue>,
    pub harness_block: Option<String>,
    pub agent_override: Option<OverrideModel>,
    pub effective: String,
    pub effective_layer: ModelLayer,
}

pub enum EffortLayer { HarnessBlock, AgentOverride, Inherited }   // "harness_block", "agent_override", "inherited"
pub struct EffortResolution {
    pub harness_block: Option<String>,
    pub agent_override: Option<SourcedValue>,
    pub effective: Option<String>,     // None exactly when Inherited: no explicit effort is written
    pub effective_layer: EffortLayer,
}

pub struct AgentResolution { pub model: ModelResolution, pub effort: EffortResolution }

// Typed per agent and harness; never a fallback string. Rendered as the message the cell or warning shows, which
// names the agent and the cause.
#[derive(Debug, thiserror::Error)]
pub enum ResolutionError {
    UnknownTier { agent: String, label: String, known: Vec<String> },          // the agent's own model; known sorted
    NoMapping { agent: String, label: String, vendor: Vendor },                 // the agent's own tier
    OverrideNoMapping { agent: String, label: String, vendor: Vendor },         // a Tier-form override's label
}

pub fn resolve(agent: &CanonicalAgent, vendor: Vendor, tiers: &TierTable, overrides: &[DeclaredOverride])
    -> Result<AgentResolution, ResolutionError>;
pub fn override_layer(overrides: &[DeclaredOverride], agent: &str, vendor: Vendor, tiers: &TierTable)
    -> Result<(Option<OverrideModel>, Option<SourcedValue>), ResolutionError>;
```

## Flows

### Resolving one cell

```text
# product:model-precedence, product:effort-precedence; reference: modules/workspace/agent_transform/renderers.py:95-304
block := the agent's block for vendor, else an empty mapping

override_layer(agent.name, vendor)                 # runs first: its error fails the cell whatever a lower layer holds
  entry := the override whose agent equals the name exactly; none -> (None, None)
  Tier(label)        model { value: tiers.cell(label, vendor).effective, tier: Some(label), source }
                     no cell -> OverrideNoMapping           # an unknown label never gets here: the load refused it
                     effort None
  Vendors(list)      the vendor's entry; absent -> (None, None)
                     model Some(id) -> { value: id, tier: None, source }   # a concrete id, even when spelled as a tier
                     model None -> None                                   # an effort-only profile
                     effort -> { value, source } when set

model
  cell          := tiers.cell(agent.model_tier, vendor)
  code_default, tier_override := the cell's, when it exists        # recorded whether or not they win
  harness_block := block["model"] when it is a string, "" included; another type is ignored without a message
  effective     := override model                 -> AgentOverride
                   else harness_block              -> HarnessBlock
                   else label not in tiers         -> UnknownTier
                   else no cell                    -> NoMapping
                   else cell.effective             -> cell.effective_layer (CodeDefault or TierOverride)

effort
  key           := effort | model_reasoning_effort | reasoningEffort, for claude | codex | opencode
  harness_block := block[key] when it is a string, else None
  effective     := override effort -> AgentOverride; else harness_block -> HarnessBlock; else None, Inherited
  # an override that sets only the model leaves the canonical effort; one that sets only the effort leaves the model
  # a block effort that is not a string, such as claude: { effort: 3 }, resolves as Inherited, yet native-fields.md
  # copies the key into the file as written: the reference's behaviour, reproduced under decision:visible-gap-policy

no layer checks that a model id or an effort value exists at its vendor
```

### Where a failure lands

`decision:agent-ready-operation/agent-model-resolution/resolution-failures`:

| Failure                                                                                              | Where                                                                                                                                                                   | Result                                                                                                                 |
| ---------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| A malformed `[model_tiers]` or `[agent_model_overrides]` entry; a Tier-form override naming no label | configuration load ([configuration model](../../../../delivered/parallel-workspaces/workspace-configuration/spec/configuration-model.md), `ModelTier`, `AgentOverride`) | `ConfigError`; every command exits 1                                                                                   |
| `[model_tiers]` not a table                                                                          | configuration load                                                                                                                                                      | read as absent, no message                                                                                             |
| `ResolutionError` or `CodexValue`, `ws init`                                                         | `project_agents`, through `native::project` ([projection contract](./native-fields.md#projection-contract))                                                             | the agent is skipped on every harness and its earlier copies are pruned; the target's success unchanged                |
| `ResolutionError` or `CodexValue`, `winter agents`                                                   | that agent and harness's cell ([agents-command.md](./agents-command.md))                                                                                                | the cell carries the error; every other cell is kept; exit 0                                                           |
| An override naming no known agent                                                                    | `check_overrides`, below; `winter agents`                                                                                                                               | one warning event in `ws init`; `matches_installed` false in `winter agents`, and in human mode alone a stderr warning |

### Overrides naming no agent

`check_overrides` of [activation.md](../../extension-management/spec/activation.md), Pass contracts, called in the
standalone target after the exclude file, so not when that target is skipped:

```rust
// crates/core/src/agent_models/overrides.rs — product:model-precedence
pub(crate) fn check_overrides(ports: &Ports<'_>, workspace: &Workspace, set: &ExtensionSet, emit: &mut Emit<'_>)
    -> Result<(), Termination>;
```

```text
# reference: modules/workspace/agent_install.py:202-245; init_service.py:196-208
no override configured  -> nothing read, no event
mode                    the configured mode, except All under "none": the reference reads agents there as under
                        "all" although nothing is projected
known                   the names of known_agents(set.extensions whose source exists, mode), unreadable files
                        skipped without a message
unknown                 the override agents not in known, sorted by code point
unknown non-empty       one AgentOverrideWarning { repo "agent_model_overrides", location "", detail naming each,
                        quoted, joined by ", " }
returns                 Ok(()); never changes the target's success
```
