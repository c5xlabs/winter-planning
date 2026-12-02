---
name: skill-drift
external: github:paul-gross/winter#598
depends-on:
  - epic:agent-ready-operation/extension-declarations
  - harness-module
  - skill-sources
  - skill-copy-content
---

# Skill drift inspection

Builds `skill_drift`, the read-only comparison of workspace and extension skill sources with what each harness holds,
which `winter doctor` reports. Builds [drift.md](../spec/drift.md), Domain (`SkillScope`, `SkillDrift`, `SkillIssue`,
and `DriftError` with its skill variants), Workspace skills, Extension skills, and One entry, sharing source selection,
naming, the transform, and the hash with [skills.md](../spec/skills.md). Delivers the skill bullets of
`product:projection-drift` and the inspection half of `engineering:projection-equivalence`; the probe failures the
reference does not catch follow `decision:agent-ready-operation/harness-projection/crash-reports`.

## Change

- `harness/drift.rs` holds `SkillScope`, `SkillDrift`, `SkillIssue` with the texts drift.md gives each, `DriftError`
  with `SkillsDirType`, `SkillNotUtf8`, and `SkillUnreadable`, and `skill_drift(files, workspace, set)`.
- Workspace drift on each harness: expected from `source_skills` under the workspace prefix; actual the owned link or
  directory entries without a staging name; `Missing` per expected name not present, `check` per one present, then
  `Orphaned` per actual name not expected, each group sorted.
- Extension drift, unless `adopt_extensions` is `none`, for each extension `adopts(mode, e, Skills)` admits whose
  manifest loads: `SkillsDirType` for a `skills_dir` that is not a string, the `Err` of `skills_root`; expected
  `<prefix>-<entry>` per skill entry of the root `skills_root` answers, never the bare prefix; actual the dashed entries
  starting with a known prefix, or every dashed entry with no prefix known; `Orphaned`, `check`, then `Missing`, as
  drift.md orders them.
- `check` on a link harness reports `NotLink`, `Dangling`, or `SourceGone`, and checks only that the link resolves; on
  the copy harness `CopyMissing` or `CopyStale` by `hash`, with `SkillNotUtf8` or `SkillUnreadable`, from the failure
  `hash` names, in place of an issue for an entry whose hash cannot be taken.
- It reads through `ReadFiles` alone: no write, no hook, no configuration change. `lib.rs` re-exports the types and
  `skill_drift`; nothing in the binary calls it yet.

## Acceptance

- Component tests over fixture workspaces with a workspace skill source and an extension `kit`, whose harness
  directories are laid out as skills.md, Install one harness, leaves them: relative links, and copies whose `SKILL.md`
  holds `transform` of the source's:
  - As laid out, every harness's workspace and extension `SkillDrift` has no issue and its `expected` count.
  - A removed `.claude/skills/ws-a` link is `Missing("ws-a")`; a link `ws-z` with no source is `Orphaned("ws-z")`.
  - A real directory at `.codex/skills/kit-a` is `NotLink`; a dangling link `Dangling`; a link whose source `SKILL.md`
    was deleted `SourceGone`; a link pointed at another existing skill directory has no issue.
  - A changed source asset makes the OpenCode copy `CopyStale`; a removed copy `CopyMissing`.
  - A skill whose directory is the prefix itself, installed as `kit`, is reported `Missing("kit-kit")`.
  - Under `none`, extension drift is empty and workspace drift is reported.
  - With every extension's manifest failing to load, the workspace skill `ws-a` on each harness is `Orphaned` in the
    extension scope.
  - `skills_dir = 3` gives `SkillsDirType` naming the extension and that extension contributes nothing; a source
    `SKILL.md` that is not UTF-8 gives `SkillNotUtf8` and no issue for its copy; a copy directory that cannot be listed
    gives `SkillUnreadable`.
- A component test: `skill_drift` leaves every file's bytes and modification time in the workspace unchanged.
- `cargo dev gate slice` exits 0.

## Out of scope

- The probe rows `winter doctor` prints from these values: `epic:agent-ready-operation/workspace-diagnostics`, which
  links to drift.md, Probe rows.
- Agent drift and `DriftError::AgentNotUtf8`: `agent-drift`.
