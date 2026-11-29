# Native fields

What one canonical agent carries into each harness's native format: the fields, their order, where the body goes, when a
tool restriction is dropped with a warning, and the contract `project_agents` answers to.
`epic:agent-ready-operation/harness-projection` serializes a `NativeAgent` (YAML frontmatter or a TOML document), names
the file `<prefix>-<file_stem><suffix>`, and writes or compares it; this leaf decides what is in it. Reference locations
are paths under `tools/winter-cli/src/winter_cli/` of `winter-workspace` at `b57b020`.

## Domain

```rust
// crates/core/src/agent_models/native.rs — engineering:native-field-accounting, product:permission-loss,
// product:effort-precedence
pub struct NativeAgent {
    pub vendor: Vendor,
    pub file_stem: String,                       // the agent's name
    pub fields: Vec<(YamlValue, YamlValue)>,     // an ordered map, keyed as YamlMapping is (canonical-agent.md): a key
                                                 // written again keeps its first place; common fields have string keys
    pub body: Option<String>,                    // claude, opencode: the prompt text after the frontmatter; codex: None
}
pub struct PermissionLoss { pub agent: String, pub vendor: Vendor }   // the dropped field is always `tools`

#[derive(Debug, thiserror::Error)]
pub enum AgentError {
    Resolution(ResolutionError),
    // registered deviation, resolution-failures: the reference fails unhandled
    CodexValue { agent: String, key: String },   // a codex field TOML cannot hold; key: the top-level field
}

// The loss is decided before the fields, so it stands when CodexValue follows, as the reference warns first
pub fn native(agent: &CanonicalAgent, vendor: Vendor, resolution: &AgentResolution)
    -> (Option<PermissionLoss>, Result<NativeAgent, AgentError>);   // Err only CodexValue

// All three harnesses, or the first AgentError; warn is called as each harness is reached.
pub fn project(agent: &CanonicalAgent, tiers: &TierTable, overrides: &[DeclaredOverride],
    warn: &mut dyn FnMut(PermissionLoss)) -> Result<Vec<NativeAgent>, AgentError>;
```

## Interfaces

### Fields per harness

```text
# reference: modules/workspace/agent_transform/renderers.py:351-521
claude    name, description, model = model.effective, tools when set ("*" or the list),
          then each key of the claude block in its order except model,
          then effort = effort.effective when set
          body: the agent body
codex     name, description, model = model.effective,
          then each key of the codex block in its order except model,
          then model_reasoning_effort = effort.effective when set,
          then developer_instructions = the body when the body is not empty
          body: None
opencode  description, model = model.effective, mode = "subagent",
          then each key of the opencode block in its order except model,
          then reasoningEffort = effort.effective when set
          body: the agent body
# a block key the common fields already hold replaces the value in place: the block wins
# a block key or value is copied as written, whatever its YAML type; another harness's block is never read
# description and model reach every harness; tools reaches only claude, or a block that writes a key named tools
codex     a field whose key is not a string, or whose value holds a null at any depth or a mapping with a key that is
          not a string -> CodexValue        # decision:agent-ready-operation/agent-model-resolution/resolution-failures
```

### Dropped tool restriction

```text
# decision:agent-ready-operation/agent-model-resolution/permission-policy; reference: renderers.py:307-332,434-439,497-502
codex      tools set, and the codex block has no key sandbox_mode         -> PermissionLoss
           # any value suppresses it; a null sandbox_mode then fails the codex render as CodexValue
opencode   tools set, and the opencode block has no key permission       -> PermissionLoss
           # any value, null included
claude     never
the agent is projected either way; nothing compares a native setting with the tool list
```

## Flows

```text
# reference: modules/workspace/agent_install.py:111-142
project(agent)
  for vendor in claude, codex, opencode:
    r := resolve(agent, vendor, tiers, overrides)   Err -> return AgentError::Resolution: a warning already given stays
        (loss, n) := native(agent, vendor, &r);  loss -> warn(loss)
    n Err -> return it
  Ok([claude, codex, opencode])
# every harness is resolved and built before any copy is written (product:projection-recovery)
```

## Projection contract

What `project_agents` ([activation.md](../../extension-management/spec/activation.md), Pass contracts) does with the
values above, declared here for `epic:agent-ready-operation/harness-projection` to implement. Each event goes through
`emit` and, where marked, with a WARNING log record, which reaches stderr as the message alone when no logging switch is
set ([output formats](../../../../delivered/parallel-workspaces/component-runtime/spec/output-formats.md), Diagnostics).

| Cause                             | Event                | repo          | location        | detail                                           | Log record | Then                                                                                                          |
| --------------------------------- | -------------------- | ------------- | --------------- | ------------------------------------------------ | ---------- | ------------------------------------------------------------------------------------------------------------- |
| `parse` fails                     | `AgentParseWarning`  | the extension | the source file | the `ParseError`                                 | yes        | the agent is not installed; its earlier copies are pruned with the prefix's other stale files                 |
| `project` returns an `AgentError` | `AgentRenderWarning` | the extension | the source file | the error, naming the agent                      | yes        | the same: no harness is written for it (`decision:agent-ready-operation/harness-projection/last-good-policy`) |
| `warn(PermissionLoss)`            | `AgentRenderWarning` | the extension | `""`            | naming the agent, the field `tools`, the harness | yes        | the agent is projected; repeated on every `ws init` that renders it                                           |

None of these changes the pass's `PassOutcome` or the target's success. `winter agents` and the drift inspection call
`native` and drop a `PermissionLoss`; a `CodexValue` there is that cell's error.
