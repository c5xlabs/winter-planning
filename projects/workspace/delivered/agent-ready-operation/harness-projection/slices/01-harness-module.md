---
name: harness-module
external: github:paul-gross/winter#588
code:
  - winter-workspace/crates/core/src/bootstrap.rs::Action
  - winter-workspace/crates/core/src/bootstrap.rs::text
---

# The harness module, its constants, pass outcomes, and report events

Lands the seam the passes stand on, before any pass: the `harness` module with its submodule files present and empty, as
`context/architecture/changes.md` asks of work built as parallel changes; the harness constants and owned names of
[skills.md](../spec/skills.md), Domain and Owned names; `PassOutcome` and `RetractOutcome` of
[init-steps.md](../spec/init-steps.md), Passes; and the `Action` variants of init-steps.md, Report events and Text, and
skills.md's `WorkspaceSkillsInstalled`. init-steps.md, Domain, states that these land first. Part of
`product:skill-discovery`, `product:agent-discovery`, and `product:projection-reconciliation`, under
`decision:agent-ready-operation/reconciliation-report` and `decision:agent-ready-operation/artifact-ownership`.

## Change

- `lib.rs` declares `harness`; `crates/core/src/harness.rs` declares the submodules `skills`, `skill_guard`,
  `skill_copy`, `agents`, `init_steps`, `drift`, and `copies`, each an empty file under `crates/core/src/harness/`, so
  each later slice fills a file of its own.
- `harness.rs` holds `HARNESSES` in Claude, Codex, OpenCode order, `skills_dir`, `agents_dir`, and `Install` (Link for
  Claude and Codex, Copy for OpenCode), and `owned(name, p)` as skills.md, Owned names, gives it, staging names
  included.
- `harness.rs` holds `PassOutcome` (`Done`, `Failed`, `Abandoned`) and `RetractOutcome` (`Done`, `Failed`, `Stopped`).
- `Action` gains `SkillCreated`, `SkillUpdated`, `SkillRemoved`, `AgentCreated`, `AgentUpdated`, `AgentRemoved`,
  `AgentParseWarning`, `AgentRenderWarning`, and `WorkspaceSkillsInstalled`, with the wire names of init-steps.md,
  Report events, and skills.md; `bootstrap::text` writes each as init-steps.md, Text, and skills.md give it, on stdout.
- `context/architecture/structure.md` gains the row of `harness.rs`, `harness/`: what it holds and what it may call,
  `bootstrap` among them for `InitEvent`, `Action`, and `Emit`; `bootstrap` calls `harness` from the workspace skills
  step on, so the two modules call each other, and the row says so.
- Nothing emits the new actions yet.

## Acceptance

- Unit tests: `HARNESSES` is Claude, Codex, OpenCode; `skills_dir` gives `.claude/skills`, `.codex/skills`,
  `.opencode/skill` and `agents_dir` `.claude/agents`, `.codex/agents`, `.opencode/agent`; `Install` is Link, Link,
  Copy.
- Unit tests of `owned` with prefix `kit`: `kit` and `kit-a` are owned; `kitx` and `ki` are not;
  `kit-.winter-staging-ab12` is owned; `kit-x-.winter-staging-ab12` is not owned by `kit` and is owned by `kit-x`.
- Unit tests of `bootstrap::text`: each new action gives its line on stdout, `[kit] skill created: <location>` through
  `[kit] agent removed: <location>`, `[kit] agent_parse_warning <detail>`, and
  `[workspace] workspace_skills_installed prefix=ws skills=2`.
- A unit test of the shape C document: a `RepoAction` of each new action carries its wire name, `skill_created` through
  `workspace_skills_installed`.
- `cargo dev gate slice` exits 0.

## Out of scope

- `ExtensionWarning`, which the skill pass also emits: `epic:agent-ready-operation/extension-declarations`.
- Emitting the events: each pass's slice.
