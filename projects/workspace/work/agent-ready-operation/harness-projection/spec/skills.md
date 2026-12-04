# Skills

Projecting skill directories into each harness's skill directory: an extension's, through the `project_skills` and
`retract_skills` passes of [init-steps.md](./init-steps.md), and the workspace's own, in the projects target. Adoption,
the manifest load, prefix overlap with live extensions, and when a pass runs are init-steps.md's; the manifest and its
`skills_dir` are
[extension-manifest.md](../../../../delivered/agent-ready-operation/extension-declarations/spec/extension-manifest.md);
each write is [writes.md](./writes.md). Reference locations are paths under `tools/winter-cli/src/winter_cli/` of
`winter-workspace` at `b57b020`.

## System

```text
crates/core/src/harness.rs              Harness directories, owned names, the pass functions
crates/core/src/harness/skills.rs       project_skills, retract_skills, workspace_skills; link and copy strategies
crates/core/src/harness/skill_guard.rs  the frontmatter name guard
crates/core/src/harness/skill_copy.rs   the OpenCode transform and the tree hash, shared with drift.md
# harness depends on extensions and agent_models; neither depends on harness
```

## Domain

```rust
// crates/core/src/harness.rs — product:skill-discovery, product:projection-ownership
// The harnesses in this order everywhere: the reference's CodeAgentVendor order (config/models.py:91-107)
pub(crate) const HARNESSES: [Vendor; 3] = [Vendor::Claude, Vendor::Codex, Vendor::Opencode];
pub(crate) fn skills_dir(v: Vendor) -> &'static str;   // ".claude/skills", ".codex/skills", ".opencode/skill"
pub(crate) fn agents_dir(v: Vendor) -> &'static str;   // ".claude/agents", ".codex/agents", ".opencode/agent"
pub(crate) enum Install { Link, Copy }                  // claude, codex: Link; opencode: Copy
                                                        // OpenCode does not follow linked directories

// crates/core/src/harness/skills.rs — engineering:projection-equivalence
pub(crate) struct SourceSkill { pub dir: PathBuf, pub installed: String }
// The skills of `root`, sorted by entry name: each entry that is a directory, links followed, holding a file
// SKILL.md. installed := prefix when the entry's name is prefix, else "<prefix>-<entry name>".
pub(crate) fn source_skills(files: &dyn ReadFiles, root: &Path, prefix: &str) -> io::Result<Vec<SourceSkill>>;
// The source skills directory of an extension, which project_skills and drift.md's extension skills share: the first
// candidate that is a directory under `source`, links followed: `declared` (the manifest's skills_dir, as
// extension-manifest.md keeps it) as written, else "skills" then ".claude/skills"; none -> None.
// Err: `declared` holds a value that is not a string; the type found
pub(crate) fn skills_root(files: &dyn ReadFiles, source: &Path, declared: Option<&Result<String, ConfigValue>>)
    -> Result<Option<PathBuf>, ValueType>;

// The project, retract, and workspace passes; PassOutcome and RetractOutcome are init-steps.md's
pub(crate) fn workspace_skills(ports: &Ports<'_>, workspace: &Workspace, emit: &mut Emit<'_>)
    -> Result<bool, Termination>;                       // false: a RepoError event, repo "workspace", was emitted

// crates/core/src/harness/skill_guard.rs
// "<dir>/SKILL.md sets `name: <value>`" for each offending skill, in source_skills order
pub(crate) fn name_offenders(files: &dyn ReadFiles, root: &Path) -> Result<Vec<String>, GuardError>;
pub(crate) enum GuardError {
    Io(io::Error),                      // root could not be listed
    NotUtf8 { path: PathBuf },          // a SKILL.md that is not UTF-8
}
```

```rust
// crates/core/src/bootstrap.rs — Action gains, beside init-steps.md's
WorkspaceSkillsInstalled,  // "workspace_skills_installed"  repo "workspace", location <root>/<skills_dir>,
                           //                               detail "prefix=<p> skills=<n>"
```

## Interfaces

### Owned names

```text
# decision:agent-ready-operation/artifact-ownership; reference: extension_skill_install.py:105-138,
# 248-262
owned(name, p)   name == p, or name starts with "<p>-"; a name holding ".winter-staging-" is owned only when it
                 starts "<p>-.winter-staging-" (writes.md), so "kit" never prunes "kit-x"'s staging tree
harness dir      absent -> no prune, nothing; present but not listable -> io::Error
link prune       in .claude/skills and .codex/skills: each entry, sorted by name, that is a symbolic link, dangling
                 included, whose name is owned and not installed this pass
copy prune       in .opencode/skill: each entry, sorted by name, that is a directory with links followed, whose name
                 is owned and not installed this pass; a link to a directory there is not removed: it fails the
                 pass, as the reference's rmtree refuses a link
never removed    a real directory or a file in .claude/skills or .codex/skills; a file or a dangling link in
                 .opencode/skill
# prefixes are not cross-checked for dash overlap: a pass for "kit" prunes the "kit-x-*" entries another extension
# installed, which that extension's own pass installs again, as in the reference (projection-ownership)
```

### Frontmatter name guard

```text
# product:skill-discovery; reference: extension_skill_install.py:378-438
root cannot be listed -> Io
for each skill of source_skills(root, any prefix):
  text      SKILL.md read as UTF-8 with universal newlines; a read failure -> skipped; not UTF-8 -> NotUtf8
  opens     text starts with "---", else no offence
  closing   the first line after line 1 whose text, trimmed, is "---"; none -> no offence
  name      the first line between them that, trimmed, starts "name:" and whose value — the text after the first ":",
            trimmed, then one pair of matching surrounding ' or " removed — is not empty
            # an indented "name:" inside a nested mapping counts, as in the reference; YAML is not parsed
```

### Projecting an extension's skills

```text
# engineering:projection-authority; reference: extension_symlink_service.py:55-104
project_skills(e, m)
  root      skills_root(e.source, m.skills_dir.as_ref()): the first candidate that is a directory under e.source, links
            followed: m.skills_dir as declared, else "skills" then ".claude/skills"; none -> None
            Err, a skills_dir that is not a string -> RepoError, Abandoned   # the reference's backstop,
                                                                             # init_service.py:322-333
    guard     root Some: name_offenders(root), before any harness directory is created
              Io                              -> RepoError, Failed      # extension_symlink_service.py:76,97-100
              NotUtf8                         -> RepoError, Abandoned
              offenders, mode "winter"        -> RepoError naming them, Failed: nothing projected or pruned
              offenders, mode "all"           -> ExtensionWarning, location e.source, detail naming them; go on
    for v in HARNESSES:  install(v, src := root, m.prefix, owner e.name)
              a RepoError or io::Error        -> RepoError, Failed; the later harnesses are not visited
  Done
# root None prunes every owned entry: a removed skills directory withdraws its skills
```

### Install one harness

```text
# reference: extension_skill_install.py:24-102,186-247
install(v, src, p, owner)          # src: the source skills directory, or None; <root> is the workspace root
  skills := src Some: source_skills(src, p), and create_dir_all(<root>/skills_dir(v)) first; src None: none
  link, per skill s     dest := <root>/skills_dir(v)/<s.installed>, target := s.dir relative to that directory,
                        lexically, never resolved
    dest a link, its text == target         -> nothing
        dest a link, other text or unreadable   -> replaced (writes.md, skill link)    SkillUpdated, location dest
    dest anything else that exists          -> RepoError "cannot create skill symlink <s.installed>: path exists and
                                               is not a symlink", the pass stops   # a refusal: Winter's only by link
        nothing at dest                         -> created by symlink (writes.md)      SkillCreated, location dest
                                               an entry that appeared since the check -> the io::Error, the pass stops
  copy, per skill s     dest := <root>/.opencode/skill/<s.installed>
    dest a directory, links followed, and hash(s.dir, s.installed) == hash(dest)   -> nothing
    dest a link, or an entry that is no directory                                 -> RepoError, the pass stops
    dest a real directory                   -> replaced (writes.md)                SkillUpdated, location dest
        nothing at dest                         -> created by rename_new (writes.md)   SkillCreated, location dest
    each new tree gets transform(s.installed) applied to its SKILL.md
  then the prune of v's kind, each removal SkillRemoved, location the path; a removal that fails -> RepoError
  # the reference's per-extension "extension_installed" line is not emitted (reconciliation-report)
```

### OpenCode transform and the tree hash

```text
# engineering:projection-equivalence; reference: extension_skill_install.py:272-323,352-375
transform(name)   applied to SKILL.md read as text with universal newlines, the result written as UTF-8 only when it
                  differs
  no leading "---"            -> "---\nname: <name>\n---\n\n" + text
  no closing "---" line       -> text unchanged
  a line between that, trimmed, starts "name:"   -> the first such line becomes "name: <name>", indentation dropped
  else                        -> "name: <name>" inserted as line 2
  # canonical sources are never written: the transform runs on the copy
hash(tree, name?) SHA-256 over every file of the tree, directories and links followed, sorted by relative path with
                  "/" separators; per file: the path's UTF-8, 0x00, the byte length in ASCII decimal, 0x00, the bytes
                  name Some: the top-level SKILL.md contributes transform(name) of its text, UTF-8 encoded
                  name None (the installed tree): every file its bytes as read
                  # a copy whose SKILL.md kept a source's CRLF line ends, because the transform left its text
                  # unchanged, never matches, so it is copied again, SkillUpdated, on every run, as the reference
                  # re-copies it, and winter doctor reports it stale (extension_skill_install.py:251-256,311-316)
                  after links are followed, an entry that is neither file nor directory — a dangling link, a FIFO, a
                  socket — is skipped silently, in either tree (extension_skill_install.py:306-316)
                  it fails naming the path, two ways drift.md, One entry, tells apart: a SKILL.md it transforms
                  that is not UTF-8, and a file or directory it cannot list or read
```

### Retracting an opted-out extension's skills

```text
# product:projection-reconciliation; reference: extension_symlink_service.py:126-157
retract_skills(owner, p)
    for v in HARNESSES: install(v, src := None, p, owner)    # the prune alone; SkillRemoved, repo owner
    a RepoError or io::Error -> Failed, no event, the later harnesses not visited
  Done
```

### Workspace skills

The projects target's step before the `winter-workspace/workspace-skills` block of
[reconciliation.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/reconciliation.md), Running
`ws init`, whatever `adopt_extensions` is.

```text
# product:skill-discovery; reference: workspace_skill_service.py:63-145, init_service.py:133
workspace_skills()
  p      the workspace `prefix` (default "ws"); a collision with a standalone prefix is the configuration model's
         PrefixCollision, so the load fails first
  root   <root>/<skills_dir> when it is a directory, links followed; else None, and every owned entry is pruned
    guard  root Some: name_offenders(root), before any harness directory is created
           offenders, or Io (workspace_skill_service.py:79,96-99) -> RepoError repo "workspace", false: nothing
                                                                      projected or pruned
           NotUtf8 -> the same; registered deviation, decision:agent-ready-operation/harness-projection/crash-reports:
                      the reference ends ws init unhandled before the standalone target
  for v in HARNESSES: install(v, src := root, p, owner "workspace"), with no Skill* event
    a RepoError or io::Error -> RepoError repo "workspace", false; the later harnesses are not visited
  false  -> the workspace-skills block is not written this run, and the target's success is false
  true   -> the block is written as reconciliation.md states; then, when the opencode install found any skill,
            WorkspaceSkillsInstalled with n that count, on every run
# Skill* events cover the extension set (decision:agent-ready-operation/reconciliation-report);
# workspace skills keep the reference's one line. Its prune does not spare a live extension whose prefix starts
# "<p>-", as in the reference: that extension's pass installs those entries again in the standalone target
```

```text
workspace_skills_installed   [workspace] workspace_skills_installed prefix=<p> skills=<n>, stdout
```
