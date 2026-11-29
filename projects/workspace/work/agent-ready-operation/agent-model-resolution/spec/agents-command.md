# `winter agents`

The read-only inspection of the tier table, the configured overrides, and each known agent's model and effort per
harness, with the state of its installed copy. The command, its `--json` flag, shape B, and its exit codes are the
[command surface](../../../../delivered/parallel-workspaces/component-runtime/spec/command-surface.md),
[output formats](../../../../delivered/parallel-workspaces/component-runtime/spec/output-formats.md), and
[results and exit codes](../../../../delivered/parallel-workspaces/component-runtime/spec/results-and-exit-codes.md);
this leaf owns the document's fields and the human layout. Resolution is [resolution.md](./resolution.md). Reference
locations are paths under `tools/winter-cli/src/winter_cli/` of `winter-workspace` at `b57b020`.

## System

```text
crates/core/src/commands/agents.rs      the node: --json; wires harness's InstalledCopies into one call to
                                        agent_models::matrix::build; the text and the fields
crates/core/src/agent_models/matrix.rs  build: the configuration, the tier table, the walk, resolution, copy state
crates/core/src/harness/                epic:agent-ready-operation/harness-projection: implements InstalledCopies
# agent_models names no harness type; harness depends on agent_models, never the reverse
```

## Domain

```rust
// crates/core/src/agent_models/matrix.rs — product:resolution-provenance, engineering:attributed-resolution
pub struct TierEntry { pub label: String, pub vendor: Vendor, pub cell: Option<TierCell> }

pub struct OverrideHarness { pub model: Option<String>, pub effort: Option<String>,
    pub error: Option<ResolutionError> }                 // error set: model and effort None
pub struct OverrideEntry {
    pub agent: String,
    pub source: ConfigFileName,
    pub matches_installed: bool,
    pub tier: Option<String>,                            // the Tier form's label
    pub harnesses: [(Vendor, Option<OverrideHarness>); 3], // None: the override does not apply to that harness
}

pub struct AgentEntry {
    pub agent: String,
    pub extension: String,
    pub installed_name: String,                          // "<prefix>-<name>"
    pub vendor: Vendor,
    pub resolution: Result<AgentResolution, AgentError>, // AgentError: native-fields.md
    pub on_disk: Option<CopyStatus>,                     // None when resolution or the native fields failed
}

pub struct Matrix { pub tiers: Vec<TierEntry>, pub agent_overrides: Vec<OverrideEntry>, pub agents: Vec<AgentEntry> }

// Loads the configuration afresh on each call, so a long-lived caller sees an edit on its next call. Writes nothing.
pub fn build(files: &dyn ReadFiles, root: &Path, copies: &dyn InstalledCopies) -> Result<Matrix, ConfigError>;
```

### Installed-copy port

Declared here; `epic:agent-ready-operation/harness-projection` implements it, as the comparison its drift inspection
also uses.

```rust
// crates/core/src/agent_models/matrix.rs
pub enum CopyStatus { InSync, Stale, Missing }   // "in_sync", "stale", "missing"
pub trait InstalledCopies {
    // The bytes ws init would write for `native` compared with the file at <root>/<vendor's agents directory>/
    // <known.prefix>-<native.file_stem><suffix>; no such file, or one that cannot be read -> Missing. Reads only.
    fn status(&self, known: &KnownAgent, native: &NativeAgent) -> CopyStatus;
}
```

## Flows

```text
# reference: modules/agents/agent_matrix_service.py:59-165; agent_transform/agent_copy_inspector.py:113-172
config   := the configuration load; Err -> the ConfigError, exit 1
tiers    := TierTable::build(config.model_tiers)
set      := extensions::resolve
known    := known_agents(set.extensions, the configured mode, on_unreadable: a WARNING log record naming the
            extension, the file, and the cause), walked once; under "none" adopts answers no, so it is empty
agents   := for vendor in claude, codex, opencode: for k in known, in walk order:
              resolve(k.agent, vendor)  Err -> { resolution: Err(Resolution), on_disk: None }
              native(k.agent, vendor)   Err -> { resolution: Err(CodexValue), on_disk: None }
              else                      -> { resolution: Ok, on_disk: copies.status(k, native) }  # always shown
tier entries      every label of tiers, sorted, then claude, codex, opencode per label; cell None where unmapped
override entries  every override, sorted by agent; per harness, override_layer(agent, vendor):
                    Err -> { None, None, error } and a WARNING log record
                    (None, None) -> None
                    else { model's value, effort's value, None }
                  matches_installed := some agents entry has this agent; under "none" every override is unmatched
exit              0, failed cells included
```

## Data

### `--json` document

One line, shape B; key order is not contract.

```text
# reference: modules/agents/matrix_reporter.py:139-235
{ "tiers": [ { "label", "harness", "code_default", "tier_override", "effective", "effective_layer" } ],
  "agent_overrides": [ { "agent", "source", "matches_installed", "tier",
                         "harnesses": { "claude", "codex", "opencode" } } ],
  "agents": [ { "agent", "extension", "installed_name", "harness", "model", "effort", "on_disk", "error" } ] }

harness              "claude" | "codex" | "opencode"
source               "config.toml" | "config.local.toml"
tier entry           an unmapped cell: code_default, tier_override, effective, effective_layer all null
tier_override        { "value", "source" } | null
effective_layer      the layer's name (tier-table.md, resolution.md)
harnesses.<h>        { "model", "effort", "error" } | null; error a message string or null; model, effort null with it
model                { "declared_tier", "code_default", "tier_override", "harness_block",
                       "agent_override": { "value", "tier", "source" } | null, "effective", "effective_layer" } | null
effort               { "harness_block", "agent_override": { "value", "source" } | null, "effective",
                       "effective_layer" } | null; effective null when inherited
on_disk              "in_sync" | "stale" | "missing" | null
error                the AgentError's message, or null; model, effort, and on_disk are null with it
order                tiers and agent_overrides as Flows sorts them; agents per harness, then walk order
```

With `--json` stdout holds the document alone. No warning is folded into it, and the unmatched-override line is not
written; the WARNING log records of Flows still reach stderr, as the message alone when no logging switch is set
([output formats](../../../../delivered/parallel-workspaces/component-runtime/spec/output-formats.md), Diagnostics;
`matrix_reporter.py:213-235`).

### Human result

Layout, styles, and glyphs are this epic's and not contract
([output formats](../../../../delivered/parallel-workspaces/component-runtime/spec/output-formats.md)):

```text
# reference: modules/agents/matrix_reporter.py:49-133; cell_text.py:16-57; models.py:25-41
Code defaults                 table: tier | claude | codex | opencode, the four built-in tiers in BUILT_IN_TIERS
                              order, each cell the built-in id
(blank line)
Global overrides              table: tier | claude | codex | opencode, every label of tiers, sorted; a cell is its
                              effective id, then "  (<source file>)" when [model_tiers] set it; "-" when unmapped
(blank line)
Effective matrix              "(no installed agents)" when agents is empty; else table agent | extension | claude |
                              codex | opencode, one row per (extension, agent), sorted by that pair; a cell is
                              "<model>", then "·<effort>" when effort is not inherited, then "  [stale]" or
                              "  [missing]" when on_disk is either; "error" when the cell failed; "-" when absent
                              # two agents of one name in one extension share a row; the later one shows
(blank line)
Legend                        Code Default, Global Override, Agent Definition, Agent Override, Inherited
stderr, human mode only       "warning: overrides matching no installed agent: <agents, joined by ", ">" when any
                              override has matches_installed false
styles                        dim code_default and inherited, cyan tier_override, white harness_block, green
                              agent_override; each id and effort in its layer's style; markers yellow; error red
```
