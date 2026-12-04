# Agents

Writing each canonical agent's rendered copies into the harness agent directories, and pruning the rest: the
`project_agents` and `retract_agents` passes of [init-steps.md](./init-steps.md). Which files are agents and how one
parses are
[canonical-agent.md](../../../../delivered/agent-ready-operation/agent-model-resolution/spec/canonical-agent.md); what
each copy holds is
[native-fields.md](../../../../delivered/agent-ready-operation/agent-model-resolution/spec/native-fields.md); this leaf
serializes, names, writes, prunes, and reports a failed render. Harness directories and their order are
[skills.md](./skills.md), Domain; each write is [writes.md](./writes.md). Reference locations are paths under
`tools/winter-cli/src/winter_cli/` of `winter-workspace` at `b57b020`.

## Domain

```rust
// crates/core/src/harness/agents.rs — product:agent-discovery, engineering:projection-equivalence
pub(crate) fn suffix(v: Vendor) -> &'static str;                 // ".md", ".toml", ".md"
// <prefix>-<native.file_stem><suffix(vendor)>: the agent's resolved name, never the file stem
pub(crate) fn file_name(prefix: &str, native: &NativeAgent) -> String;
// The bytes ws init writes for one copy; drift.md compares against the same bytes
pub(crate) fn serialize(native: &NativeAgent) -> Vec<u8>;
```

## Interfaces

### Serializing

```text
# reference: modules/workspace/agent_transform/renderers.py:335-348,351-521
claude, opencode   "---\n" + yaml_dump(fields) + "---\n", then "\n" and the body when the body is not empty
  yaml_dump        a block-style YAML mapping of fields, in order, that PyYAML 6.0's yaml.safe_load reads back to the
                   same values: a string a YAML 1.1 reader would take for another type (yes, on, null, 1.0, …) is
                   quoted, and non-ASCII text is written as itself; quoting style, layout, and folding are the
                   emitter's (decision:functional-parity)
codex              a TOML document of fields, in order, developer_instructions included as a field, serialized by the
                   toml crate (engineering:toml-library); parity is of the values it deserializes to
                   (decision:toml-parity)
# a copy the reference wrote that differs from these only in layout compares Stale and is rewritten once, AgentUpdated
bytes              the text encoded as UTF-8
```

### Projecting an extension's agents

```text
# product:agent-discovery, product:projection-recovery; reference: agent_install.py:65-164,250-295
project_agents(e, m)
  root   agents_root(e, m) of canonical-agent.md; Err, an agents_dir that is not a string -> RepoError, Failed
         # the reference's per-repository backstop, init_service.py:322-333
  live   per harness, the file names written this pass
  root Some: tiers := TierTable::build of the workspace configuration; overrides := its agent_model_overrides
    for f in candidate_files(root):
      text      read as canonical-agent.md, Reading; a read failure, or bytes that are not UTF-8
                                -> RepoError naming f, Failed: the copies written so far stay and no prune runs
                # Failed, not Abandoned: the agent pass is the extension's last, so nothing else is skipped
                # (init_service.py:324-331 for not UTF-8, agent_install.py:159-161 for unreadable)
      parse     Unbuildable -> RepoError naming f, Failed, as a source that is not UTF-8: the reference's backstop
                catches it (canonical-agent.md, Parsing)
                any other Err, NameUnsafe included -> Failures while projecting, its parse row; next file
      project   native-fields.md's project, warn -> its tools row;
                Err -> its render row; next file: no harness is written for this agent
      for n in the three NativeAgents, in HARNESSES order:
        dir := <root>/agents_dir(n.vendor); create_dir_all(dir)
        name := file_name(m.prefix, n); write(dir/name, serialize(n)); add name to live[n.vendor]
        an io::Error -> RepoError naming the path, Failed: the earlier harnesses keep this agent's new copy, and no
                        prune runs
  for v in HARNESSES: prune(<root>/agents_dir(v), m.prefix, live[v]), each removal AgentRemoved
    an io::Error -> RepoError, Failed: the later harnesses are not pruned
  Done
# two agents with one name write one file per harness; the later write wins, as in the reference
# root None: every owned copy is pruned, so a removed agents directory withdraws its agents
```

### Failures while projecting

What `project_agents` does with a failed `parse` or `project` of
[canonical-agent.md](../../../../delivered/agent-ready-operation/agent-model-resolution/spec/canonical-agent.md) and
[native-fields.md](../../../../delivered/agent-ready-operation/agent-model-resolution/spec/native-fields.md). Each event
goes through `emit` and, where marked, with a WARNING log record, which reconcile's calling thread writes from the event
([init-steps.md](./init-steps.md), Log records) and which reaches stderr as the message alone when no logging switch is
set ([output formats](../../../../delivered/parallel-workspaces/component-runtime/spec/output-formats.md), Diagnostics).

| Cause                             | Event                | repo          | location        | detail                                           | Log record | Then                                                                                          |
| --------------------------------- | -------------------- | ------------- | --------------- | ------------------------------------------------ | ---------- | --------------------------------------------------------------------------------------------- |
| `parse` fails, not `Unbuildable`  | `AgentParseWarning`  | the extension | the source file | the `ParseError`                                 | yes        | the agent is not installed; its earlier copies are pruned with the prefix's other stale files |
| `project` returns an `AgentError` | `AgentRenderWarning` | the extension | the source file | the error, naming the agent                      | yes        | the same: no harness is written for it (`decision:agent-ready-operation/last-good-policy`)    |
| `warn(PermissionLoss)`            | `AgentRenderWarning` | the extension | `""`            | naming the agent, the field `tools`, the harness | yes        | the agent is projected; repeated on every `ws init` that renders it                           |

None of these changes the pass's `PassOutcome` ([init-steps.md](./init-steps.md), Passes) or the target's success.

### One write

```text
# engineering:projection-authority; reference: agent_install.py:250-273
write(path, bytes)
  path a symbolic link, dangling included   -> replace(path, bytes, None): the link replaced by the file in one rename,
                                               never followed           AgentUpdated
                                               # the legacy link to a canonical source; its target is not read or
                                               # changed
  path a file whose bytes equal bytes       -> nothing                  # no timestamp churn
  path a file whose bytes differ            -> update(path)             AgentUpdated
  path a file that cannot be read           -> mode := writable_mode(path), the file port's, which opens it for
                                               writing; an io::Error -> the write fails: io::Error
                                               else replace(path, bytes, Some(mode))   AgentUpdated
                                               # the reference swallows the read error and writes in place, so a file
                                               # it cannot open for writing fails and one it can keeps its mode
                                               # (agent_install.py:266-273, core/internal/local_filesystem.py:60-61)
  nothing at path                           -> update(path)             AgentCreated
  path a directory                          -> the write fails: io::Error
  # update and replace are the file port's (writes.md); event location: the path, detail ""
```

### Prune and retraction

```text
# decision:agent-ready-operation/artifact-ownership; reference: agent_install.py:166-200,275-295
prune(dir, p, live)
  dir no directory -> nothing; dir cannot be listed -> io::Error
  each entry, sorted by name, whose name starts "<p>-" (the bare prefix is never an agent), not in live, and that is a
  file with links followed or a symbolic link, dangling included -> removed; a directory is never removed
retract_agents(owner, p)
  for v in HARNESSES: prune(<root>/agents_dir(v), p, {}), each removal AgentRemoved, repo owner
    a directory that cannot be listed -> Failed, no event
    an entry that cannot be removed   -> Stopped: no event, the later harnesses left as they are
  Done
```
