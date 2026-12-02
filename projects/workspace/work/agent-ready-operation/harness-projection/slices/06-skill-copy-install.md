---
name: skill-copy-install
external: github:paul-gross/winter#593
depends-on:
  - file-port-writes
  - skill-copy-content
  - skill-link-install
---

# Installing and pruning OpenCode skill copies, and skill retraction

Completes `install` with the Copy harness, OpenCode: each source skill copied whole beside its destination, given the
transform, and moved into place by one rename or one swap, and the owned copies no longer installed pruned. Adds
`retract_skills`, the prune alone over every harness. Builds [skills.md](../spec/skills.md), Install one harness (copy),
Owned names (copy prune), and Retracting an opted-out extension's skills, with the skill copy rows of
[writes.md](../spec/writes.md), Interfaces, and its Flows. Delivers the copy half of `product:skill-discovery` and
`product:projection-ownership`, the copied-skill bullet of `product:projection-recovery`, and the copied-skill parts of
`engineering:projection-failure-accounting`, under `decision:agent-ready-operation/write-recovery`.

## Change

- `install` for the Copy harness: a destination that is a directory, links followed, whose `hash` equals the source's
  with the installed name is left alone; a link, or an entry that is no directory, is a refusal that stops the pass; a
  real directory is replaced, `SkillUpdated`; an absent one is created, `SkillCreated`.
- Each new tree is `copy_tree` to a staging name with `transform(installed)` applied to its `SKILL.md`, written only
  when it differs. A new copy goes in by `rename_new`; a replaced one by `exchange`, after which the staging name, now
  holding the old tree, is removed.
- `rename_new` failing `EINVAL` or `ENOTSUP` falls back to `rename`. `exchange` failing `EINVAL` or `ENOTSUP` falls back
  to renaming the destination aside to a second staging name, renaming the new tree in, and removing the old one. An old
  tree that cannot be removed stays under its staging name for the prune. Every error path removes the new tree's
  staging name before the error returns.
- The copy prune: each entry of `.opencode/skill`, sorted by name, that is a directory with links followed, whose name
  is owned and was not installed this pass, removed, `SkillRemoved`, staging trees of the prefix included; a link to a
  directory there fails the pass; a file or a dangling link stays.
- `retract_skills(owner, p)` runs `install` with no source on each harness in order, `Done`, or `Failed` with no event
  when a removal or a directory read fails, the later harnesses not visited.
- Nothing calls `install` or `retract_skills` yet.

## Acceptance

- Unit tests over `OsFiles` in a temporary tree, prefix `kit`:
  - A first run copies `kit-a` with its assets and a `SKILL.md` naming `kit-a`, `SkillCreated`; the source's `SKILL.md`
    is unchanged; a second run emits nothing and leaves the copy's modification times unchanged.
  - A changed source asset makes the next run replace the copy, `SkillUpdated`, with the new asset and no staging entry
    left.
  - An edited file in the copy is replaced on the next run, `SkillUpdated`.
  - A source whose `SKILL.md` keeps CRLF line ends under a `name: kit-a` line is copied again on every run,
    `SkillUpdated`.
  - A link `kit-a` at the destination to a directory whose hash differs from the source's is refused and stops the pass,
    and the directory it points to is unchanged.
  - An owned directory `kit-old` and a leftover `kit-.winter-staging-x1` are pruned, `SkillRemoved` each; a file
    `kit-note`, a dangling link `kit-gone`, and `kit-x-.winter-staging-x1` stay; a link `kit-l` to a directory fails the
    pass.
- Failure-injection unit tests with a `WriteFiles` double over a temporary tree:
  - `copy_tree` failing leaves the destination as it was and no staging entry.
  - `exchange` failing `EINVAL` takes the fallback, and the destination ends with the new tree.
  - `exchange` failing `EIO` leaves the old tree whole at the destination and no staging entry.
  - `rename_new` failing `ENOTSUP` takes `rename`, which fails over an entry another run put there, ending the pass.
  - The removal of the old tree failing leaves it under its staging name, and the next run's prune removes it.
- A unit test: `retract_skills("kit", "kit")` over three harnesses holding owned links and copies removes them, one
  `SkillRemoved` each with repo `kit`, and returns `Done`; a link directory that cannot be listed returns `Failed` and
  leaves the later harnesses as they were.
- A unit test of two threads, each installing from its own source root, whose skill `a` differs between the two, into
  one OpenCode directory in a loop while a third reads `kit-a`: every read that finds `kit-a` sees one source's tree
  whole, a pass that fails fails only as writes.md, Flows, gives two runs at once, and after both end the copy hashes
  equal to one of the two sources.
- `cargo dev gate slice` exits 0.

## Out of scope

- Wiring retraction into `ws init`: `projection-steps`.
- Competing `ws init` processes: `workspace-skills`.
- The probe that reports a stale copy: `skill-drift`.
