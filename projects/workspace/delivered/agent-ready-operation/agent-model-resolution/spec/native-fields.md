# Native fields

What one canonical agent carries into each harness's native format: the fields, their order, where the body goes, when a
tool restriction is dropped with a warning. `epic:agent-ready-operation/harness-projection` serializes a `NativeAgent`
(YAML frontmatter or a TOML document), names the file `<prefix>-<file_stem><suffix>`, and writes or compares it; this
leaf decides what is in it. Reference locations are paths under `tools/winter-cli/src/winter_cli/` of `winter-workspace`
at `b57b020`.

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

Every `pub` item of this Domain is `pub` inside its private module and re-exported by name from `lib.rs`, each module's
names on a `pub use` line of its own (`context/architecture/changes.md`, A domain module), so an entry is reachable, and
passes the gate, before the first reader in the library calls it.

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
codex     a field whose key is not a string, or whose value holds anything TOML cannot hold, at any depth: a null, a
          binary, a set, a mapping with a key that is not a string, or an int outside the signed 64-bit range
          -> CodexValue        # decision:agent-ready-operation/agent-model-resolution/resolution-failures
          # the reference writes such an int (tomlkit), which TOML 1.0 refuses and the toml crate cannot hold: which
          # values the library can serialise is the library's, so this one is no registered deviation
          # (decision:toml-parity, engineering:toml-library); a claude or opencode field holding one is copied as written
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
# every harness is resolved and built before any copy is written (decision:agent-ready-operation/last-good-policy)
```

## Readers

`project`, which calls `native`, is called by harness-projection's agent pass, which writes each `NativeAgent` and
reports a failed `parse` or `project` as its
[agents.md](../../../../work/agent-ready-operation/harness-projection/spec/agents.md), Failures while projecting, gives;
and by `winter agents` and the drift inspection, which drop a `PermissionLoss` and read a `CodexValue` as that cell's
error.
