# Drift

The read-only inspection of projected skills and agent copies that `winter doctor` reports, and the installed-copy state
this epic adds to `winter agents`. It shares source selection, naming, the transform, the hash, and serialization with
[skills.md](./skills.md) and [agents.md](./agents.md), so "in sync" means what `ws init` would leave. It writes nothing,
runs no hook, and changes no configuration. Its probe rows are the shared contract
`epic:agent-ready-operation/workspace-diagnostics` links to (Probe rows, below); the agent-name uniqueness and
override-target checks the reference probe also runs read
[canonical-agent.md](../../../../delivered/agent-ready-operation/agent-model-resolution/spec/canonical-agent.md)'s walk
and are that epic's. Reference locations are paths under `tools/winter-cli/src/winter_cli/` of `winter-workspace` at
`b57b020`.

## Domain

```rust
// crates/core/src/harness/drift.rs — product:projection-drift, engineering:projection-equivalence
pub enum SkillScope { Workspace, Extensions }
pub struct SkillDrift { pub vendor: Vendor, pub scope: SkillScope, pub expected: usize, pub issues: Vec<SkillIssue> }
pub enum SkillIssue {                       // each carries the installed name
    Missing(String),                        // "missing: <n> (source exists, not projected)"
    Orphaned(String),                       // "orphaned: <n> (no live source)"
    NotLink(String),                        // "broken: <n> (expected symlink, found non-symlink)"
    Dangling(String),                       // "broken symlink: <n> (target missing)"
    SourceGone(String),                     // "broken: <n> (source SKILL.md missing)"
    CopyMissing(String),                    // "missing copy: <n>"
    CopyStale(String),                      // "stale copy: <n> (content hash mismatch)"
}
pub struct AgentDrift {
    pub vendor: Vendor,
    pub expected: usize,
    pub issues: Vec<AgentIssue>,            // each carries the file name
    pub failures: Vec<(String, AgentError)>,// file name, cause; sorted by file name, then message
}
pub enum AgentIssue {
    Orphaned(String),                       // "orphaned copy: <f> (no live canonical source)"
    Unreadable(String),                     // "missing copy: <f> (read error)"
    Stale(String),                          // "stale copy: <f> (transform mismatch)"
    Missing(String),                        // "missing copy: <f> (canonical source exists, copy absent)"
}

// registered deviation, decision:agent-ready-operation/harness-projection/crash-reports: each is a failure the
// reference's probe does not catch, ending winter doctor with a traceback
pub enum DriftError {
    SkillsDirType { extension: String },    // skills_dir not a string: no prefix and no expected skills from it
                                            // (skill_probe_service.py:256)
    SkillNotUtf8 { path: PathBuf },         // a SKILL.md the copy hash reads as text: that entry gets no issue
                                            // (skill_probe_service.py:349, extension_skill_install.py:312)
    SkillUnreadable { path: PathBuf },      // a file or directory of either tree the copy hash cannot list or
                                            // read: that entry gets no issue
                                            // (skill_probe_service.py:348-350, extension_skill_install.py:306,316)
    AgentNotUtf8 { extension: String, path: PathBuf },  // a candidate agent file: not in known, so its copies are
                                            // Orphaned (agent_copy_inspector.py:113-121)
}

// Workspace drift for the three harnesses, then, unless adopt_extensions is "none", extension drift for each
pub fn skill_drift(files: &dyn ReadFiles, workspace: &Workspace, set: &ExtensionSet)
    -> (Vec<SkillDrift>, Vec<DriftError>);
// Empty under "none"; known is canonical-agent.md's walk, made once by the caller, whose on_unreadable keeps a
// SourceError::NotUtf8 as an AgentNotUtf8 here and logs the rest, as the reference does; its on_uncaught is the
// caller's (workspace-diagnostics, borrowed-results.md, Agents) (decision:reference-crashes)
pub fn agent_drift(files: &dyn ReadFiles, workspace: &Workspace, set: &ExtensionSet, known: &[KnownAgent])
    -> Vec<AgentDrift>;

// crates/core/src/harness/copies.rs — the copy comparison agent drift and `winter agents` share
pub enum CopyStatus { InSync, Stale, Missing }   // "in_sync", "stale", "missing"
pub struct OnDisk<'f> { pub files: &'f dyn ReadFiles, pub root: PathBuf }
impl OnDisk<'_> { pub fn status(&self, prefix: &str, native: &NativeAgent) -> CopyStatus; }
```

## Interfaces

### Workspace skills

```text
# reference: modules/doctor/skill_probe_service.py:67-150
expected   source_skills(<root>/<skills_dir>, the workspace prefix) of skills.md; a source that cannot be listed
           -> none, no message
actual     per harness, each entry of its skill directory that is a link or a directory, links followed, whose name
           is owned by the prefix and holds no ".winter-staging-" (writes.md)
issues     per expected name, sorted: Missing when not in actual, else check(entry); then per actual name not
           expected, sorted: Orphaned
```

### Extension skills

```text
# reference: modules/doctor/skill_probe_service.py:152-311
for e in set.extensions where adopts(mode, e, Skills):
    m := manifest::load; Err -> e contributes nothing, not even its prefix
  m.skills_dir not a string -> DriftError::SkillsDirType, and e contributes nothing
  prefixes += m.prefix
  root := skills_root(e.source, m.skills_dir.as_ref()) of skills.md, project_skills' root; None, or a root that cannot be
          listed -> no expected skills
  expected += for each entry of root, sorted, a directory holding SKILL.md: "<m.prefix>-<entry name>"
              # never the bare prefix, so a skill installed as the bare prefix is reported Missing, as the
              # reference does
actual     per harness, each entry that is a link or a directory, links followed, whose name has a "-" and, when
                      any prefix is known, starts "<prefix>-" for one of them; a name holding ".winter-staging-" is skipped
           # with no prefix known every dashed entry is collected, workspace skills included, and each is Orphaned
issues     per actual name, sorted: Orphaned when not expected, else check(entry); then per expected name not in
           actual, sorted: Missing
```

### One entry

```text
# reference: modules/doctor/skill_probe_service.py:315-345
check, link harness   not a link -> NotLink; dangling -> Dangling; the source directory or its SKILL.md gone ->
                      SourceGone; else healthy
                      # only resolution is checked: a link to another directory that exists is healthy
check, copy harness   not a directory, links followed -> CopyMissing;
                                            hash(source, installed) != hash(entry) -> CopyStale (skills.md's hash); else healthy
                      a source SKILL.md that is not UTF-8 -> DriftError::SkillNotUtf8, no issue for the entry
                      a file or directory of either tree that cannot be listed or read -> DriftError::SkillUnreadable,
                      no issue for the entry
```

### Agent copies

```text
# reference: modules/doctor/agent_probe_service.py:70-185, agent_transform/agent_copy_inspector.py:101-172
per harness v:
  expected   for k in known, in walk order: r := resolve(k.agent, v); Err -> failures += (name, the error), where
             name := "<k.prefix>-<k.agent.name><suffix(v)>"; else native(k.agent, v) (its PermissionLoss
             dropped); CodexValue -> failures likewise; else expected[file_name] := OnDisk.status(k.prefix, native)
             # a later agent of the same file name replaces the earlier, as the later write does
  prefixes   the prefix of every e of set.extensions where adopts(mode, e, Agents) and the manifest loads,
             whether or not it has agents
  actual     each entry of <root>/agents_dir(v) that is a file, links followed, whose name has a "-" and starts
             "<prefix>-" for a known prefix; with no prefix known, none
  issues     per actual name, sorted, skipping names in failures: Orphaned when not expected; Unreadable when its
             status is Missing; Stale when Stale; then per expected name not in actual, sorted: Missing
# an agent whose source fails to read or parse is not in known, so its copy is Orphaned; a resolution error is a
# failure naming its cause, never Orphaned
# per harness: an agent whose claude resolution fails and codex succeeds has its codex copy checked, though ws init
# skipped it on every harness, as in the reference
```

### Installed copies

```text
# reference: agent_transform/agent_copy_inspector.py:165-172
OnDisk.status(prefix, native)
  path := <root>/agents_dir(native.vendor)/file_name(prefix, native)
  not a file, links followed -> Missing; cannot be read -> Missing
  its bytes == serialize(native) -> InSync; else Stale
```

### Copy state in `winter agents`

```text
# product:projection-drift; reference: modules/agents/agent_matrix_service.py:59-165; matrix_reporter.py:49-235
the command node of agent-model-resolution's agents-command.md, after matrix::build:
  per agents entry   native Some -> on_disk := OnDisk { files, root: matrix.root }.status(entry.prefix, native);
                     native None -> on_disk None
  --json             each agents entry gains "on_disk": "in_sync" | "stale" | "missing" | null; null with "error"
  human              an agent cell gains "  [stale]" or "  [missing]", yellow, after its effort, when on_disk is either
# always shown, as in the reference; no resolution is made here beyond the entry's own
```

### Probe rows

Declared here; `epic:agent-ready-operation/workspace-diagnostics` renders each value as this row and links to this table
rather than restating it.

| Value                           | Probe name                                                         | Status           | Message, when no issue                  |
| ------------------------------- | ------------------------------------------------------------------ | ---------------- | --------------------------------------- |
| `SkillDrift`, Workspace         | `workspace skill discoverability: <v>`                             | warn when issues | `<expected> workspace skill(s) in sync` |
| `SkillDrift`, Extensions        | `skill discoverability: <v>`                                       | warn when issues | `<expected> skill(s) in sync`           |
| `AgentDrift`                    | `agent copies: <v>`                                                | warn when issues | `<expected> agent(s) in sync`           |
| each of `AgentDrift`'s failures | `agent tier: <v>`                                                  | warn             | the error                               |
| each `DriftError`               | `skill source: <extension or path>` or `agent source: <extension>` | warn             | the cause                               |

`<v>` is `claude-code`, `codex`, or `opencode`. A row with issues joins their texts with `"; "`; source is `skills` or
`agents` (`modules/doctor/skill_probe_service.py:13`, `agent_probe_service.py:34`). A workspace or extension skill row
with no expected skill and nothing projected passes with `0 workspace skill(s) in sync` or `0 skill(s) in sync`.
