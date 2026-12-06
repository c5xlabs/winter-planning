---
name: skill-results
external: github:paul-gross/winter#712
depends-on:
  - doctor-run
  - epic:agent-ready-operation/harness-projection
---

# Skill results: the drift of each harness's skill projections

Adds `doctor::borrowed::skills` and calls it as step 8 of `run`, after `provision`. Builds
[borrowed-results.md](../spec/borrowed-results.md), Skills, and its Adoption gate for skills, over
`harness::drift::skill_drift`, `SkillDrift`, and `DriftError` of the harness-projection
[drift spec](../../../../delivered/agent-ready-operation/harness-projection/spec/drift.md), whose Probe rows give each
row's name, status, and message. Delivers the `skills` source of the first bullet of
`product:workspace-health-inventory`, the workspace-skills half of its adoption bullet, the skill part of
`engineering:health-shared-judgement`, and the `skills` part of `engineering:health-result-isolation`. A `DriftError`
row is a registered deviation of `decision:agent-ready-operation/harness-projection/crash-reports`.

## Change

- `skills` calls `skill_drift(files, workspace, set)` once and writes one row per `SkillDrift`, in the order returned,
  with source `skills` and the name, status, and message of drift.md, Probe rows.
- A Workspace row with issues carries ``Run `winter ws init` to sync workspace skill projections.``, an Extensions row
  with issues ``Run `winter ws init` to sync skill projections.``, and a row with no issue no remediation.
- Each `DriftError` then gives one `warn` named `skill source: <…>` with the error's text and no remediation:
  `SkillsDirType` names the extension, and `SkillNotUtf8` and `SkillUnreadable` name the path relative to
  `workspace.root`, or the whole path when it is outside it.
- Under `adopt_extensions = "none"` only the workspace rows come, since `skill_drift` answers the workspace scope alone.
- It reads files alone and writes nothing.
- `context/standards/testing.md`, Tiers, adds `crates/core/tests/skill_drift.rs` to the component tests that call an
  entry a command does reach: it calls `skill_drift` directly to assert on the typed `SkillDrift` and `DriftError`
  values, which doctor's rows only render.

## Acceptance

- Unit tests of `skills` (`workspace:unit-test`) over `MemoryFiles`: a workspace skill projected on every harness gives
  `pass` rows `workspace skill discoverability: <v>` with `1 workspace skill(s) in sync` for `claude-code`, `codex`, and
  `opencode`, then the three `skill discoverability: <v>` rows, all with no remediation.
- A unit test: a workspace skill with no Claude Code link gives `warn` `workspace skill discoverability: claude-code`
  with the issue's text and the workspace remediation; an extension skill missing on Codex gives `warn`
  `skill discoverability: codex` with the extension remediation.
- A unit test: no skill anywhere gives six `pass` rows, `0 workspace skill(s) in sync` and `0 skill(s) in sync`.
- Unit tests: a manifest whose `skills_dir` is `1` gives `warn` `skill source: <extension>`; an extension skill whose
  `SKILL.md`, read for the copy hash, is not UTF-8 gives `warn` `skill source: <path relative to root>`; a source
  outside `<root>` is named by its whole path; each follows every drift row.
- A unit test: under `adopt_extensions = "none"`, only the three workspace rows come.
- A unit test of `run`: a `SKILL.md` that cannot be read gives its `skill source` `warn`, and the drift rows before it
  and the other sources' results are still there.
- `cargo dev gate slice` exits 0 (`workspace:slice-gate`).

## Out of scope

- Repairing a projection: `ws init`, under `product:diagnostic-repair-separation`.
