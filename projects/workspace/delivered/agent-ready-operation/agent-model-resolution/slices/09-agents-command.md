---
name: agents-command
external: github:paul-gross/winter#587
depends-on:
  - agent-walk
  - tier-table
  - cell-resolution
  - native-fields
  - epic:agent-ready-operation/extension-declarations
---

# `winter agents` shows each agent's resolved model and effort per harness

Adds `matrix::build`, the `agents` command, and its topic. Builds [agents-command.md](../spec/agents-command.md) entire:
System, Domain, Flows, and Data, with its row of [resolution.md](../spec/resolution.md), Where a failure lands; the
command, `--json`, shape B, and exit codes are the delivered
[command surface](../../../../delivered/parallel-workspaces/component-runtime/spec/command-surface.md),
[output formats](../../../../delivered/parallel-workspaces/component-runtime/spec/output-formats.md), and
[results and exit codes](../../../../delivered/parallel-workspaces/component-runtime/spec/results-and-exit-codes.md).
Delivers `product:resolution-provenance`; the `winter agents` halves of the agent-files and repeated-name bullets of
`product:canonical-agent-input`; the per-cell failure and unmatched-override bullets of `product:model-precedence` for
`winter agents`; the native-values bullet of `product:effort-precedence`; and `engineering:attributed-resolution`, the
command reading the same `resolve` and `native` the projection reads. Under
`decision:agent-ready-operation/agent-model-resolution/resolution-failures`, `decision:reference-crashes`, and
`decision:parallel-workspaces/workspace-configuration/domain-reporting`.

## Change

- `agent_models/matrix.rs` holds `TierEntry`, `OverrideHarness`, `OverrideEntry`, `AgentEntry`, `Matrix`, and `build` as
  agents-command.md, Domain, gives them. `build` loads the configuration afresh, builds the `TierTable`, resolves the
  extension set, walks `known_agents` once, and fills the entries as Flows gives them; `on_unreadable`, `on_uncaught`,
  and a failed `override_layer` each write a WARNING log record through the `Diagnostics` it is handed. A
  `PermissionLoss` is dropped. It writes no file.
- `crates/core/src/commands/agents.rs` registers `agents [--json]` and makes one call to `build`. With `--json` it
  writes the one-line document of agents-command.md, Data, and nothing else to stdout; otherwise the human result of
  that section, then, when any override has `matches_installed` false, the unmatched-override line on stderr. A
  `ConfigError` ends as `Termination::Config`, exit 1; every other run exits 0, failed cells included.
- `crates/core/topics/agents.md` describes the command: which files are agents, the model and effort layers and which
  wins, an inherited effort, the document's fields and layer names, a failed cell, and an unmatched override; `root`
  references it.
- The `agent_models` row of `context/architecture/structure.md` gains `config_load` and `diagnostics` among what the
  module may call.

## Acceptance

- A component test of `--json` in a fixture workspace with an extension holding agents `alpha` (tier `opus`, a claude
  block model) and `beta` (tier `sonnet`), a local `[model_tiers.opus]` codex remap, a shared custom tier mapping claude
  alone, and a shared override giving `beta` an effort-only codex profile: `tiers` lists every label sorted, each with
  claude, codex, and opencode, the custom label's codex and opencode entries all null and the opus codex entry
  `tier_override` with source `config.local.toml` at `tier_override`; `agents` lists the claude entries, then codex,
  then opencode, each in walk order; alpha's claude model is at `harness_block` with its lower layers recorded; beta's
  codex effort is at `agent_override` with source `config.toml` and its model at `code_default`; an effort-less cell has
  effort `effective` null at `inherited`.
- A component test: an override naming no agent is listed with `matches_installed` false; in human mode stderr holds the
  unmatched-override line naming it; with `--json` stdout holds the document alone and stderr no such line.
- A component test: an agent of an unknown tier has three entries, each with model and effort null and an `error` naming
  the agent and the label, while every other entry is intact; an agent whose codex block holds a null has an error in
  its codex entry alone; a Tier-form override whose label has no codex cell gives its codex harness an error and a
  WARNING record on stderr; each run exits 0.
- A component test: an agent file that does not parse, and one that is not UTF-8, each give a WARNING record naming the
  extension, the file, and the cause, and the other agents are listed; `README.md` and `agents/sub/gamma.md` are not
  listed.
- A component test: two agents named `alpha` in one extension are two entries per harness in `--json` and one row in the
  human matrix.
- A component test: under `adopt_extensions = "none"` `agents` is empty, every override has `matches_installed` false,
  and the human matrix reads `(no installed agents)`.
- A component test: a `[model_tiers]` label naming an unknown vendor exits 1 with the `ConfigError` on stderr and
  nothing on stdout.
- A unit test of `build` over `MemoryFiles`: two calls with the local file edited between them give the edited value on
  the second call.
- A component test: no file of the fixture changes across every run above.
- A unit test of the human result: the Code defaults table lists the four built-in tiers in `BUILT_IN_TIERS` order; a
  Global overrides cell set by the local file reads `<id>  (config.local.toml)`; an unmapped cell reads `-`; an agent
  cell reads `<model>·<effort>`, or `<model>` when the effort is inherited, or `error`.
- The topic coverage and command-span tests pass with `agents` among the visible commands.
- `cargo dev gate slice` exits 0.

## Out of scope

- The installed copy's state in each agent cell: `epic:agent-ready-operation/harness-projection`, which adds it to this
  command.
- Recorded parity scenarios of `winter agents`: every agent entry of the reference carries that copy state, which this
  command lacks until harness-projection adds it.
- The doctor warning of a name repeated across extensions: `epic:agent-ready-operation/workspace-diagnostics`.
