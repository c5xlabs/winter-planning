# Agent model resolution requirements

For `epic:agent-ready-operation/agent-model-resolution`.

## Read a canonical agent (product:canonical-agent-input)

A harness engineer can author one agent definition and distinguish its common intent from harness-native settings.

Acceptance:

- Canonical identity, description, model tier, tools, body, and per-harness overrides are recognized with actionable
  diagnostics for malformed input.
- Agents are the `*.md` files directly in an agents directory other than `README.md`; nested files are not agents and do
  not appear installed.
- Omitted fields, unknown fields, and duplicate names follow
  `decision:agent-ready-operation/agent-model-resolution/canonical-compatibility`.
- Duplicate canonical identities across extensions are reported by `winter doctor`, owned by
  `epic:agent-ready-operation/workspace-diagnostics`, not by installation.

## Resolve models deliberately (product:model-precedence)

An engineer can remap a tier or target one agent without editing extension source, and can predict which setting wins.

Acceptance:

- Model precedence is agent-specific workspace override, canonical harness model, configured tier mapping, then built-in
  tier default; personal versus shared config merging follows the workspace configuration contract.
- Built-in `fable`, `opus`, `sonnet`, and `haiku` tiers and custom tiers can map separately to Claude Code, Codex, and
  OpenCode model identifiers; overriding a built-in vendor cell retains its other built-in cells. The built-in cells are
  those of `decision:agent-ready-operation/agent-model-resolution/default-catalog`.
- A bare agent override string selects a tier for all harnesses; a per-harness string or profile model is a concrete
  identifier, even if its spelling matches a tier.
- An unknown tier label, a missing vendor mapping, a malformed override, and an override naming no known agent each
  produce a message naming the cause and the affected agent or override, with failure boundaries under
  `decision:agent-ready-operation/agent-model-resolution/resolution-failures`.
- Resolution does not claim that a configured identifier exists, is available to the user, or has a vendor-certified
  capability rank.

## Resolve reasoning effort separately (product:effort-precedence)

An engineer can adjust an agent's reasoning effort without accidentally replacing its model or discarding unrelated
harness settings.

Acceptance:

- A per-harness profile can set model, effort, or both; effort-only configuration preserves ordinary model resolution.
- Workspace profile effort wins over canonical native effort; absent profile effort preserves canonical effort, and an
  absent effort at both layers means harness/session inheritance rather than an invented explicit default.
- Effective effort projects to Claude `effort`, Codex `model_reasoning_effort`, and OpenCode `reasoningEffort`.
- Effort strings are shown as configured native values, not represented as validated vendor support.

## Explain effective settings (product:resolution-provenance)

A person or agent can inspect the same resolution used for installation, including why their personal setting won.

Acceptance:

- Inspection exposes effective tier mappings, configured agent overrides including unmatched targets, and each known
  agent's per-harness model and effort.
- Results identify built-in defaults, configured tier values, canonical harness overrides, agent overrides, and the
  shared/local source of configured values; non-applicable and failed resolution are distinguishable.
- `winter agents --json` writes one document of `tiers`, `agent_overrides`, and `agents`, with the reference tool's
  fields and layer and source values (`modules/agents/matrix_reporter.py:140-240`); diagnostics go to stderr.
- Editing configuration is visible on the next inspection without restarting a long-lived caller.
- Inspection remains read-only and can show a cell-level error without hiding other cells or presenting it as a
  configuration-load success for the failed cell.
- Each agent cell always shows its installed copy's state, as the reference tool does, compared by
  `epic:agent-ready-operation/harness-projection` without a separate model resolution policy in the drift checker.

## Expose permission loss (product:permission-loss)

An engineer learns when a canonical tool restriction is dropped for a harness that has no equivalent field, unless the
agent declares that harness's own access setting, under
`decision:agent-ready-operation/agent-model-resolution/permission-policy`.

Acceptance:

- The canonical `tools` list is kept for Claude and dropped for Codex and OpenCode.
- Dropping it warns, naming the agent and harness, unless the agent's `codex:` block sets `sandbox_mode` or its
  `opencode:` block sets `permission`; then it is dropped without a warning.
- The agent is installed either way; a dropped tool list never refuses projection.
- Native access settings are copied as written, never invented or translated from the tool list.
