---
name: workspace-skills
external: github:paul-gross/winter#594
depends-on:
  - harness-module
  - skill-sources
  - skill-link-install
  - skill-copy-install
code:
  - winter-workspace/crates/core/src/bootstrap.rs::reconcile_loaded
---

# Workspace skills in the projects target of `ws init`

Adds `workspace_skills`, which projects the workspace's own skills into the three harnesses under the workspace prefix,
and runs it in the projects target of bare `ws init`, before the `winter-workspace/workspace-skills` exclude block,
under every `adopt_extensions` mode. Builds [skills.md](../spec/skills.md), Workspace skills, and the
`WorkspaceSkillsInstalled` line, in the run order of
[reconciliation.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/reconciliation.md). Delivers the
workspace-skill bullets of `product:skill-discovery`, the workspace prefix bullet of `product:projection-ownership`, and
the workspace-skills half of the `adopt_extensions = "none"` bullet of `product:projection-reconciliation`; the
not-UTF-8 `SKILL.md` follows `decision:agent-ready-operation/harness-projection/crash-reports`, and competing runs
`decision:agent-ready-operation/write-recovery`.

## Change

- `harness/skills.rs` holds `workspace_skills`: the root `<root>/<skills_dir>` when it is a directory, links followed,
  else none, and every owned entry pruned; the guard before any harness directory is created, an offender, `Io`, or
  `NotUtf8` each a `RepoError` with repo `workspace` and nothing projected or pruned; then `install` on each harness
  with owner `workspace` and no `Skill*` event, a failure a `RepoError` with repo `workspace` and the later harnesses
  not visited.
- `bootstrap::reconcile_loaded` runs it right before the `winter-workspace/workspace-skills` block. When it returns
  false the block is not written this run and the projects target fails; when it returns true the block is written as
  before, then `WorkspaceSkillsInstalled` follows with `prefix=<p> skills=<n>` whenever the OpenCode install found any
  skill.
- `context/architecture/structure.md`'s `bootstrap.rs` row lists `harness` among what it may call.
- The `ws/init` topic's Projects step states that workspace skills are projected into `.claude/skills`, `.codex/skills`,
  and `.opencode/skill` under the workspace prefix, whatever `adopt_extensions` is.

## Acceptance

- Component tests of `ws init` over a fixture workspace with `skills/a/SKILL.md` and `skills/b/SKILL.md` and the default
  prefix:
  - A first run leaves links `ws-a` and `ws-b` in `.claude/skills` and `.codex/skills`, copies `ws-a` and `ws-b` in
    `.opencode/skill` whose `SKILL.md` names them, one `workspace_skills_installed` event with `prefix=ws skills=2`, and
    no `skill_*` event.
  - A repeat run emits the same `workspace_skills_installed` event and changes no entry's modification time.
  - With `adopt_extensions = "none"`, the same projection.
  - With `skills_dir = "own"` and the skills under `own/`, the same projection from there.
  - Removing `skills/b` removes `ws-b` from all three harnesses on the next run.
  - A `skills/a/SKILL.md` setting `name: x` gives one `repo_error` with repo `workspace` naming it, the projects target
    fails, the workspace-skills block is absent from the exclude file, no harness directory is created, and the command
    exits 1.
  - A `skills/a/SKILL.md` that is not UTF-8 gives the same, and the standalone target still runs.
  - A real directory `.claude/skills/ws-a` gives a `repo_error` naming it; `.codex/skills` and `.opencode/skill` are not
    written.
  - A workspace `prefix` equal to a standalone's `prefix` ends `ws init` with the configuration error before any target
    starts.
- An executable test: two `winter-workspace ws init` processes started together over one isolated workspace whose skill
  `a` is changed between rounds, for several rounds; each process exits 0 or with a `repo_error` that writes.md, Flows,
  gives two runs at once; no copy is ever left holding part of a tree; a third run exits 0 and leaves every copy equal
  to its source as `hash` compares it.
- Every recorded `ws-init` scenario replays unchanged.
- `cargo dev gate full` exits 0.

## Out of scope

- Extension skills: `skill-pass` and `projection-steps`.
- The workspace-skills exclude block itself, which is `epic:parallel-workspaces/workspace-bootstrap`'s and unchanged.
