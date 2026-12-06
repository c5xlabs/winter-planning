---
name: skill-link-install
external: github:paul-gross/winter#592
depends-on:
  - harness-module
  - file-port-writes
  - skill-sources
---

# Installing and pruning skill links

Builds `install(v, src, p, owner)` for the two harnesses whose `Install` is `Link`, Claude Code and Codex: each source
skill linked into the harness skill directory under its installed name, and the owned links no longer installed pruned.
Builds [skills.md](../spec/skills.md), Install one harness (link), and Owned names (link prune), with the staging name
and skill link rows of [writes.md](../spec/writes.md), Interfaces. Delivers the link half of `product:skill-discovery`
and of `product:projection-ownership`, and part of `engineering:projection-authority` and
`engineering:projection-equivalence`, under `decision:agent-ready-operation/artifact-ownership` and
`decision:agent-ready-operation/write-recovery`.

## Change

- `harness/skills.rs` holds `install` for a Link harness: with a source, the harness skill directory is created and each
  skill's link target is the skill directory relative to the harness skill directory, lexically, never resolved; a link
  with that text is left alone; a link with other text, or one whose text cannot be read, is replaced by a link made at
  a staging name and renamed over it, `SkillUpdated`; an absent destination gets `symlink`, `SkillCreated`; anything
  else at the destination is the refusal "cannot create skill symlink <name>: path exists and is not a symlink", and the
  pass stops.
- Staging names are `<p>-.winter-staging-<suffix>` in the destination's directory, created exclusively and retried with
  a new `fastrand` suffix on `EEXIST`; every error path removes the staging entry before it returns.
- The link prune: with the harness directory absent, nothing; otherwise each entry, sorted by name, that is a symbolic
  link, dangling included, whose name is owned by `p` and was not installed this pass, removed through the port's
  `remove`, `SkillRemoved`. A real directory or a file is never removed. A removal that fails, or a directory that
  cannot be listed, is the pass's error.
- Each event's repo is `owner`, its location the path, its detail empty. A caller can run `install` without `Skill*`
  events, as skills.md, Workspace skills, does.
- `context/architecture/structure.md`'s `fastrand` row names the staging suffix of `harness/skills.rs`, and its
  `programs.rs` row no longer calls that file the one library source that draws a random number.
- `install` for the Copy harness is not built here; nothing calls `install` yet.

## Acceptance

- Unit tests over `OsFiles` in a temporary tree, prefix `kit`, one per row of the link install:
  - A first run links `kit-a` and `kit-b` with relative targets and emits two `SkillCreated`; a second run emits nothing
    and leaves each link's modification time unchanged.
  - A link with other text is replaced, `SkillUpdated`.
  - A real directory at `kit-a` is refused with the message, nothing after it is installed or pruned, and the
    directory's files are unchanged.
  - A dangling owned link `kit-old` and a live one `kit-gone` are removed, `SkillRemoved` each; the target of `kit-gone`
    survives.
  - A real directory `kit-old`, a file `kit-note`, and a link `other-a` stay.
  - A skill installed as the bare prefix `kit` is linked as `kit`.
  - A link `kit-x-a` is pruned by the pass for `kit`, as skills.md, Owned names, notes.
- A unit test: with the source `None`, every owned link is pruned and the harness directory is not created when absent.
- A unit test: a harness skill directory that is itself a link to a directory is followed, and the links land in its
  target.
- A unit test: after the workspace root is moved, every link it made still resolves to its source skill.
- Unit tests with a `WriteFiles` double: a `symlink` at the destination failing `EEXIST`, as when an entry appeared
  after the check, ends the pass with that error; a failing rename leaves no staging entry; a staging name that exists
  is retried under another suffix.
- A unit test: a source skill's files and the files a link resolves to are byte for byte unchanged after any run.
- `cargo dev gate slice` exits 0.

## Out of scope

- The OpenCode copy and its prune: `skill-copy-install`.
- Which root a pass installs from, and what the refusal does to the pass: `skill-pass` and `workspace-skills`.
