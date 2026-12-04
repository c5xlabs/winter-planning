---
name: projection-steps
external: github:paul-gross/winter#597
depends-on:
  - epic:agent-ready-operation/extension-declarations
  - skill-pass
  - skill-copy-install
  - agent-copy-writes
code:
  - winter-workspace/crates/core/src/bootstrap.rs::reconcile_loaded
  - winter-workspace/crates/core/src/bootstrap.rs::fan_out
  - winter-workspace/crates/core/src/bootstrap.rs::reconcile
---

# Projection and retraction in the standalone target of `ws init`

Adds this epic's steps to the standalone target of bare `ws init`: projecting each adopted extension on its checkout's
worker and then each adopted project extension, and, after the second resolution, retracting each opted-out repository
against the live prefixes. Builds [init-steps.md](../spec/init-steps.md), System, Domain (`project`, `retract`,
`live_prefixes`), Projecting one extension (its skill pass), Retracting an opted-out repository, Adoption off, and the
skill lines of Flows, Changing the set, over the two resolutions
[extension-set.md](../../../../delivered/agent-ready-operation/extension-declarations/spec/extension-set.md) wires into
`bootstrap::reconcile`. Delivers `product:projection-reconciliation` for skills and retraction, the retraction, prefix,
and failed-manifest bullets of `product:projection-ownership`, and `engineering:projection-transitions`, under
`decision:agent-ready-operation/activation-ownership` and `decision:agent-ready-operation/reconciliation-report`; a
failed retraction is silent under `decision:visible-gap-policy`, and a `HooksNotTable` manifest is a warning under
`decision:reference-crashes`.

## Change

- `harness/init_steps.rs` holds `project`: nothing when `adopts(mode, e, Skills)` is false; else `manifest::load`, whose
  failure is a `RepoError` with repo `e.name` and false, then `project_skills`; true when it returns `Done`.
- It holds `live_prefixes` and `retract` as init-steps.md, Retracting an opted-out repository, gives them: an opted-out
  repository not adopted for `Retraction`, whose manifest fails to load, or whose prefix overlaps a live one, is left
  with no event; otherwise `retract_skills` and then `retract_agents`, false when either is `Failed`.
- `bootstrap::reconcile_loaded` runs, inside the standalone target: on each standalone's worker, after `checkout::run`
  when every step was Ok and the standalone is a member of `extensions`, `refresh_manifest` then `project`; after every
  standalone has finished, a second fan-out of `project` over the `Project` members of `extensions` whose source exists;
  after the second resolution, `retract` over each member of `opted_out` whose source exists, one at a time, in list
  order. Each false result fails the target.
- `reconcile_loaded` hands `retract` and `live_prefixes` the invocation's `diagnostics`, and `retract` the `sink`, as
  extension-set.md, Domain, gives them; they write their WARNING log records through it, under
  `decision:parallel-workspaces/workspace-configuration/domain-reporting`.
- Under `adopt_extensions = "none"` no step reads anything.
- The `ws/init` topic's Standalones step states that each adopted extension's skills are projected and each opted-out
  repository's are withdrawn, that removing an extension or changing its prefix withdraws nothing, and that
  `adopt_extensions = "none"` leaves every projected skill and agent copy in place.

## Acceptance

- Component tests of `ws init` over fixture workspaces whose standalones clone fixture remotes, prefix `kit` unless
  stated:
  - A standalone `kit` with a manifest and skills `a` and `b`, cloned by this run, ends with `kit-a` and `kit-b` on all
    three harnesses and one `skill_created` event each, repo `kit`; a repeat run emits no `skill_*` event.
  - A project `pk` with `projects/pk/winter-ext.toml` and skill `c` ends with `pk-c` on all three harnesses.
  - Under `all`, a standalone `bare` with no manifest and a `skills/d` directory ends with `bare-d`.
  - Setting `extension = false` on `kit` removes its skills and the agent copies placed under `kit-` in all three agent
    directories, one `skill_removed` or `agent_removed` event each, repo `kit`.
  - The same opt-out while a live extension's prefix is `kit-x` or `kit` removes nothing.
  - Removing `kit`'s entry, or changing its `prefix` to `kat`, removes none of the `kit-` artifacts.
  - With `adopt_extensions = "none"`, every `kit-` artifact stays and no `skill_*` or `agent_*` event is emitted.
  - A `kit` manifest that fails to load gives one `repo_error` with repo `kit`, the earlier `kit-` artifacts stay, and
    the command exits 1.
  - A real directory at `.claude/skills/kit-a` gives one `repo_error`, a second extension is still projected, and the
    command exits 1.
  - A standalone whose clone fails is not projected.
  - An opted-out repository whose manifest's `hooks` is not a table is not retracted and one WARNING line naming it
    reaches stderr; with `--json` stdout holds events alone.
  - With an opted-out repository present, a live extension whose manifest's `hooks` is not a table gives a `repo_error`
    from its projection and one WARNING line naming it from `live_prefixes`, and its prefix shields nothing from
    retraction.
  - An opted-out repository whose `.claude/skills` cannot be listed ends the standalone target failed with no
    `repo_error`, and the command exits 1.
- Every recorded `ws-init` scenario replays unchanged.
- `cargo dev gate full` exits 0.

## Out of scope

- The agent pass of `project`: `agent-pass`.
- Exclude lines, the context file, and the override check, later in the same target:
  `epic:agent-ready-operation/extension-management` and `epic:agent-ready-operation/agent-model-resolution`.
- What `ws prune` removes after an entry is dropped: `epic:agent-ready-operation/extension-declarations` and
  [prune.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/prune.md).
