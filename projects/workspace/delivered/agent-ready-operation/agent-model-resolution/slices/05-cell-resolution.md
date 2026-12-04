---
name: cell-resolution
external: github:paul-gross/winter#583
depends-on:
  - module-scaffold
  - tier-table
---

# Resolve one agent's model and effort for one harness, with every layer

Adds `resolve` and `override_layer`: one agent's model and effort for one harness, each contributing layer recorded with
its source, and failures as typed values. Builds [resolution.md](../spec/resolution.md), Domain and Resolving one cell.
Delivers the precedence, override-meaning, per-agent failure, and no-availability-claim bullets of
`product:model-precedence`, the layering bullets of `product:effort-precedence`, `engineering:override-kinds`, and the
typed results of `engineering:attributed-resolution`, under
`decision:agent-ready-operation/agent-model-resolution/resolution-failures`: an agent's own failures are per cell, and a
tier is consulted only when no override and no per-harness model applies.

## Change

- `agent_models/resolve.rs` holds `OverrideModel`, `ModelResolution`, `EffortLayer`, `EffortResolution`,
  `AgentResolution`, and `ResolutionError` as resolution.md, Domain, gives them, and `resolve` and `override_layer` as
  Resolving one cell gives them: the override layer first, so its error fails the cell whatever a lower layer holds;
  then the model layers; then the effort under the harness's own key.
- `ModelResolution` records the cell's `code_default` and `tier_override` whenever the cell exists, and the block's
  model whenever it is a string, whether or not they win; `effective_layer` names the winner.
- A Tier-form override is a tier selection for every harness; a Vendors-form string or profile model is a concrete id,
  even when it is spelled as a tier label. Nothing checks that a model id or an effort value exists at its vendor.
- Each `ResolutionError` message names the agent and the cause: the unknown label with the known labels sorted, or the
  label and the harness without a mapping.
- `lib.rs` re-exports the types and both functions on the `resolve` line.

## Acceptance

- A unit test of precedence for an agent of tier `opus`: with a claude override profile model, a claude block `model`,
  and a `[model_tiers]` remap of `opus.claude`, the claude cell is the override's id at `AgentOverride`, with the block
  model, the remap with its source, and the built-in id each still recorded; without the override it is the block's at
  `HarnessBlock`; without the block model, the remap at `TierOverride`; without the remap, the built-in id at
  `CodeDefault`.
- A unit test: a bare override `haiku` gives every harness the haiku cell's effective id, with `tier` `haiku` and its
  source; a Vendors override giving codex the string `opus` gives the codex cell `opus` as written, with no `tier`, and
  leaves the other harnesses to their lower layers.
- A unit test: an effort-only codex profile leaves the codex model to the lower layers and sets the effort at
  `AgentOverride`; a model-only claude profile keeps the block's `effort` at `HarnessBlock`.
- Unit tests of the effort keys: `effort` for claude, `model_reasoning_effort` for codex, `reasoningEffort` for
  opencode; another harness's key is not read; with no effort at either layer the effort is `Inherited` with no
  `effective`; a claude block `effort: 3` is `Inherited`.
- Unit tests of the block model: `model: ""` wins at `HarnessBlock`; `model: 5` is ignored without a message.
- Unit tests of failures: an agent of tier `mystery` fails every harness with `UnknownTier` listing the known labels
  sorted, unless that harness's block sets a model or an override applies; a custom tier mapping claude alone resolves
  claude and fails codex with `NoMapping`; a Tier-form override whose label has no codex cell fails codex with
  `OverrideNoMapping` even when the agent's codex block sets a model.
- Unit tests of `override_layer`: no override for the agent gives `(None, None)`, as does a Vendors override that does
  not name the harness; an override for `Alpha` does not apply to the agent `alpha`.
- A unit test: a white-space model id in `[model_tiers]` resolves as written.
- `cargo dev gate slice` exits 0.

## Out of scope

- The native fields built from a resolution: `native-fields`.
- The tables over every known agent and the unmatched overrides: `agents-command`.
- `ws init` skipping an agent whose resolution fails: `epic:agent-ready-operation/harness-projection`.
