---
name: native-fields
external: github:paul-gross/winter#584
depends-on:
  - module-scaffold
  - tier-table
  - cell-resolution
---

# Build each harness's native fields and report a dropped tool restriction

Adds `native` and `project`: what one canonical agent carries into each harness's native format, and the warning when a
tool restriction is dropped. Builds [native-fields.md](../spec/native-fields.md) entire: Domain, Fields per harness,
Dropped tool restriction, and Flows. Delivers `product:permission-loss`, the projection bullet of
`product:effort-precedence`, and the rendering side of `engineering:native-field-accounting`, under
`decision:agent-ready-operation/agent-model-resolution/permission-policy`,
`decision:agent-ready-operation/agent-model-resolution/resolution-failures`, whose `CodexValue` failure is a registered
deviation, and `decision:agent-ready-operation/last-good-policy`: every harness is built before any copy is written.

## Change

- `agent_models/native.rs` holds `NativeAgent`, `PermissionLoss`, and `AgentError` as native-fields.md, Domain, gives
  them; each `AgentError` message names the agent and the cause, the top-level key for `CodexValue`.
- `native(agent, vendor, resolution)` decides the loss first, then builds the fields in the order Fields per harness
  gives, from the agent and the resolution's effective model and effort; only that harness's block is read.
- `project(agent, tiers, overrides, warn)` resolves and builds claude, codex, and opencode in that order, calls `warn`
  with each loss as its harness is reached, and returns the first `AgentError`, or all three.
- `lib.rs` re-exports the types and both functions on the `native` line.

## Acceptance

- Unit tests of the field order: claude is `name`, `description`, `model`, `tools`, the claude block's keys except
  `model`, then `effort`, with the body; codex is `name`, `description`, `model`, the codex block's keys except `model`,
  `model_reasoning_effort`, then `developer_instructions` holding the body, with no body; opencode is `description`,
  `model`, `mode` `subagent`, the opencode block's keys except `model`, then `reasoningEffort`, with the body and no
  `name`.
- Unit tests: an empty body gives codex no `developer_instructions`; an `Inherited` effort gives no effort field; a
  block `effort: 3` with no override is copied as written while the effort is `Inherited`.
- Unit tests of the blocks: a claude block `description` replaces the common value in its place; a block `model` is not
  copied and the resolved model stands; a codex block's keys never reach the claude or opencode fields; a block's `on:`
  key is written as the key `true`; a codex block writing `tools` carries it to codex.
- Unit tests of `tools`: `"*"` and a list reach claude as written; neither reaches codex or opencode.
- Unit tests of the loss: `tools` set and no codex `sandbox_mode` key is a codex `PermissionLoss`; a `sandbox_mode` of
  any string suppresses it; an opencode `permission: null` suppresses the opencode loss; claude never loses; an agent
  with no `tools` has no loss.
- Unit tests of `CodexValue`: a null at any depth, a byte string, a set, a mapping with an int key, and a top-level key
  that is not a string each fail codex naming the top-level key, and so does an int of 2^64, which a claude block
  carries to the claude fields as written; a codex `sandbox_mode: null` with `tools` set gives no loss and fails with
  `CodexValue`; a codex block holding a null and no `sandbox_mode`, with `tools` set, gives the loss and then
  `CodexValue`.
- Unit tests of `project`: an agent of an unknown tier returns `Resolution` before any `NativeAgent`; an agent whose
  codex block holds a null calls `warn` with its codex loss, returns `CodexValue`, and never reaches opencode; a valid
  agent returns claude, codex, and opencode in that order.
- `cargo dev gate slice` exits 0.

## Out of scope

- Serializing a `NativeAgent` as YAML frontmatter or TOML, naming its file, and writing or comparing it:
  `epic:agent-ready-operation/harness-projection`.
- Comparing a native access setting with the tool list: nothing does, under the permission-policy decision.
