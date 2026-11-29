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
Every file update goes through the component runtime's file port and its lock, and a copied skill is built beside its
destination and renamed into place rather than deleted and then copied. Both are hardening no caller can observe, so
neither is a registered deviation (`decision:visible-gap-policy`); a run that stops partway leaves what the next run
repairs.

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
