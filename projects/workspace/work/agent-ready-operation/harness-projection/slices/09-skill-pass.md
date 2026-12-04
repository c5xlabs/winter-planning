---
name: skill-pass
external: github:paul-gross/winter#596
depends-on:
  - epic:agent-ready-operation/extension-declarations
  - skill-sources
  - skill-copy-install
---

# The skill pass of one extension

Builds `project_skills(e, m)`: from an extension and its loaded manifest, take the source skills directory `skills_root`
chooses, run the frontmatter name guard under the adoption mode, and install on each harness under the manifest's
prefix. Builds [skills.md](../spec/skills.md), Projecting an extension's skills, returning the `PassOutcome` of
[init-steps.md](../spec/init-steps.md), Passes. `Extension`, `ExtensionManifest`, its `skills_dir`, and
`ExtensionWarning` are
[extension-set.md](../../../../delivered/agent-ready-operation/extension-declarations/spec/extension-set.md)'s and
[extension-manifest.md](../../../../delivered/agent-ready-operation/extension-declarations/spec/extension-manifest.md)'s.
Delivers the extension-skill bullets of `product:skill-discovery`, the refusal bullet of `product:projection-ownership`,
and part of `engineering:projection-authority`.

## Change

- `harness/skills.rs` holds `project_skills`: the root is `skills_root(e.source, m.skills_dir.as_ref())`; its `Err`, a
  `skills_dir` that is not a string, is a `RepoError` and `Abandoned`.
- With a root, `name_offenders` runs before any harness directory is created: `Io` is a `RepoError` and `Failed`;
  `NotUtf8` a `RepoError` and `Abandoned`; offenders under `winter` a `RepoError` naming them and `Failed`, with nothing
  projected or pruned; offenders under `all` an `ExtensionWarning` with location `e.source` and detail naming them, and
  the pass goes on.
- Then `install` on each harness in order, source the root, prefix `m.prefix`, owner `e.name`, with `Skill*` events; a
  refusal or `io::Error` is a `RepoError` with repo `e.name` and `Failed`, the later harnesses not visited. Otherwise
  `Done`.
- `context/architecture/structure.md`'s `harness` row lists `extensions` among what it may call.
- No root prunes every owned entry on each harness, so a removed skills directory withdraws its skills.
- Nothing calls it yet.

## Acceptance

- Unit tests over a temporary tree with `Extension` and `ExtensionManifest` values built in the test, prefix `kit`:
  - `skills/a` and `.claude/skills/b` both present projects `kit-a` alone; with only `.claude/skills/b`, `kit-b`; with
    `skills_dir = "own"` and `own/` absent, nothing is projected from `skills/` and every owned entry is pruned.
  - `skills_dir = 3` gives one `RepoError` and `Abandoned`, and no harness directory is created.
  - A `SKILL.md` setting `name` under `winter` gives one `RepoError` naming it and `Failed`; an owned link already in
    `.claude/skills` stays.
  - The same under `all` gives one `ExtensionWarning` and projects every skill, the offender included.
  - A `SKILL.md` that is not UTF-8 gives `Abandoned`.
  - A real directory at `.codex/skills/kit-a` gives `Failed`; `.claude/skills` holds the new links and `.opencode/skill`
    is not written.
  - A clean run returns `Done` with one `SkillCreated` per skill and harness, in harness order.
- `cargo dev gate slice` exits 0.

## Out of scope

- Loading the manifest, the adoption gate, and running the pass in `ws init`: `projection-steps`.
- The agent pass, which `Abandoned` skips: `agent-pass`.
