# Harness projection decisions

## Artifact ownership (decision:agent-ready-operation/harness-projection/artifact-ownership)

**Decider:** product owner

Ownership is by prefix, as in the reference tool, with no ownership record or marker: a skill or agent artifact named
under a live extension's or the workspace's prefix in a harness directory is Winter's, so it may be overwritten or
pruned, and an edited one is replaced on the next run. Pruning removes only what the reference tool removes: symlinks in
the Claude Code and Codex skill directories, any directory in the OpenCode skill directory, and files or symlinks in the
agent directories. A real directory in the Claude Code or Codex skill directories, or any directory in an agent
directory, is never pruned, and a skill symlink never replaces an existing path that is not a symlink. The owner accepts
that an agent file or OpenCode skill directory a user places under such a prefix can be lost. With nothing recorded
beyond the prefix, there is no legacy or invalid ownership to adopt.

## Last good output (decision:agent-ready-operation/harness-projection/last-good-policy)

**Decider:** product owner

No previous good copy is retained, as in the reference tool: an agent whose canonical source fails to parse, or whose
model fails to resolve for any harness, is skipped with a warning, and since it is not live its earlier copies are
pruned on every harness. All harness renders of an agent still complete before any of its copies is written, so a
failure never updates some harnesses and leaves others stale.

## Concurrent writes and recovery (decision:agent-ready-operation/harness-projection/write-recovery)

**Decider:** product owner

Nothing excludes one projection run from another, as in the reference tool, and no transaction spans the harnesses.
Agent copies are written through the component runtime's file port, by its locked update or its locked replace; skill
links and copied skills change by single renames, a copied skill built beside its destination and swapped into place, or
on a filesystem that cannot swap renamed aside and in, rather than deleted and then copied. These are hardening no
caller can observe on a run that completes, so none is a registered deviation (`decision:visible-gap-policy`). They
cover the process stopping, not a crash of the host: no directory is synced. A run that stops partway leaves what the
next run repairs.

## Supported harness versions (decision:agent-ready-operation/harness-projection/harness-compatibility)

**Decider:** product owner

As in the reference tool, no harness version is checked or named as a baseline. Projection writes its fixed Claude Code,
Codex, and OpenCode layouts and passes each agent's native override block through as written, with no diagnosis of
fields a harness version may not support. Evidence against real harness versions belongs to
`epic:rust-adoption/parity-validation`, not to this epic's acceptance.

## Legacy context shim (decision:agent-ready-operation/harness-projection/legacy-shim)

**Decider:** product owner

The binary never touches `CLAUDE.winter.md`, the root file an older Winter generated. The reference tool deletes it on
every `ws init` and reports the removal, without reading it; the file is no longer in use, so that cleanup is dropped
rather than kept or moved to migration, and the difference is a registered deviation. A workspace that still has one
deletes it by hand.

## Failures the reference does not catch (decision:agent-ready-operation/harness-projection/crash-reports)

**Decider:** product owner

Where the reference tool ends a command with an unhandled error and a traceback, the binary reports the failure and goes
on: a workspace `SKILL.md` that is not UTF-8 is a workspace-skills repository error in `ws init`, which skips the
workspace-skills exclude block and fails the projects target while the run continues; in `winter doctor`, a `skills_dir`
that is not a string, a `SKILL.md` that is not UTF-8 read for the copy hash, and an agent source that is not UTF-8 are
each a probe error naming that extension or source. This is a registered deviation, following the precedent of
`decision:agent-ready-operation/extension-management/manifest-policy`'s `[hooks]` and
`decision:agent-ready-operation/agent-model-resolution/resolution-failures`' Codex values.

## Agent names (decision:agent-ready-operation/harness-projection/agent-names)

**Decider:** product owner

An agent whose resolved name, file stem included, holds `/` or `\`, or is `.` or `..`, fails to parse: it is skipped
with a parse warning and its earlier copies are pruned, under
`decision:agent-ready-operation/harness-projection/last-good-policy`, so no copy is written outside its harness
directory. The reference tool writes `<prefix>-<name>` as given, so this is a registered deviation, alongside the prefix
refusal of `decision:agent-ready-operation/extension-management/manifest-policy`.
