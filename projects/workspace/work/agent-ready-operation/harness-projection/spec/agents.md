# Agents

Writing each canonical agent's rendered copies into the harness agent directories, and pruning the rest, through the
`project_agents` and `retract_agents` pass contracts of [activation.md](../../extension-management/spec/activation.md).
Which files are agents and how one parses are
[canonical-agent.md](../../agent-model-resolution/spec/canonical-agent.md); what each copy holds, and the events a
failure owes, are [native-fields.md](../../agent-model-resolution/spec/native-fields.md) and its
[projection contract](../../agent-model-resolution/spec/native-fields.md#projection-contract); this leaf serializes,
names, writes, and prunes. Harness directories and their order are [skills.md](./skills.md), Domain; each write is
[writes.md](./writes.md). Reference locations are paths under `tools/winter-cli/src/winter_cli/` of `winter-workspace`
at `b57b020`.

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
  yaml_dump        PyYAML 6.0's yaml.dump(fields, default_flow_style=False, allow_unicode=True, sort_keys=False,
                   width=120) is normative: key order kept, block style, keys and values as their YAML types
codex              tomlkit 0.14.0's dumps of a document holding fields in order is normative, developer_instructions
                   included as a field
bytes              the text encoded as UTF-8
```

### Projecting an extension's agents

```text
# product:agent-discovery, product:projection-recovery; reference: agent_install.py:65-164,250-295
project_agents(e, m)
  root   agents_root(e, m) of canonical-agent.md; an agents_dir that is not a string -> RepoError, Failed
  live   per harness, the file names written this pass
  root Some: tiers := TierTable::build of the workspace configuration
    for f in candidate_files(root):
      text      read as canonical-agent.md, Reading; a read failure, or bytes that are not UTF-8
                                -> RepoError naming f, Failed: the copies written so far stay and no prune runs
                # Failed, not Abandoned: the agent pass is the extension's last, so nothing else is skipped
                # (init_service.py:324-331 for not UTF-8, agent_install.py:159-161 for unreadable)
            parse     Err, including canonical-agent.md's NameUnsafe -> the projection contract's parse row; next file
      project   native-fields.md's project, warn -> the projection contract's tools row;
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

### One write

```text
# engineering:projection-authority; reference: agent_install.py:250-273
write(path, bytes)
  path a symbolic link, dangling included   -> replace(path, bytes): the link replaced by the file in one rename,
                                               never followed           AgentUpdated
                                               # the legacy link to a canonical source; its target is not read or
                                               # changed
  path a file whose bytes equal bytes       -> nothing                  # no timestamp churn
  path a file whose bytes differ            -> update(path)             AgentUpdated
  path a file that cannot be read           -> replace(path, bytes)     AgentUpdated
                                               # the reference swallows the read error and writes
                                               # (agent_install.py:266-273)
  nothing at path                           -> update(path)             AgentCreated
  path a directory                          -> the write fails: io::Error
  # update and replace are the file port's (writes.md); event location: the path, detail ""
```

### Prune and retraction

```text
# decision:agent-ready-operation/harness-projection/artifact-ownership; reference: agent_install.py:166-200,275-295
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

## Open questions

- An agent copy that cannot be removed during retraction stops retraction with no message (activation.md, Open
  questions); this leaf reproduces it and takes the answer that question gets.
