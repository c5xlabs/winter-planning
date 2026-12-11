# Agent-ready operation decisions

## Extension declaration ownership (decision:agent-ready-operation/extension-declaration-ownership)

**Decider:** product owner

Which repositories are extensions, how each is adopted, and what its manifest declares are
`epic:agent-ready-operation/extension-declarations`', split out of `epic:agent-ready-operation/extension-management`
with `product:agent-ready-operation/extension-declarations/extension-inventory`,
`product:agent-ready-operation/extension-declarations/extension-activation`, and their specs, which take that epic's
scope. Activation, hook dispatch, agent resolution, and projection all read these declarations, and
executable-extensions' hooks and checks are among their consumers while extension-management's activation is not a
prerequisite of them, so leaving them in extension-management made it and executable-extensions depend on each other.
`decision:agent-ready-operation/extension-declarations/manifest-policy` and
`decision:agent-ready-operation/extension-declarations/adoption-policy` move with them.

## Artifact ownership (decision:agent-ready-operation/artifact-ownership)

**Decider:** product owner

Ownership is by prefix, as in the reference tool, with no ownership record or marker: a skill or agent artifact named
under a live extension's or the workspace's prefix in a harness directory is Winter's, so it may be overwritten or
pruned, and an edited one is replaced on the next run. Pruning removes only what the reference tool removes: symlinks in
the Claude Code and Codex skill directories, any directory in the OpenCode skill directory, and files or symlinks in the
agent directories. A real directory in the Claude Code or Codex skill directories, or any directory in an agent
directory, is never pruned, and a skill symlink never replaces an existing path that is not a symlink. The owner accepts
that an agent file or OpenCode skill directory a user places under such a prefix can be lost. With nothing recorded
beyond the prefix, there is no legacy or invalid ownership to adopt.

## Last good output (decision:agent-ready-operation/last-good-policy)

**Decider:** product owner

No previous good copy is retained, as in the reference tool: an agent whose canonical source fails to parse, or whose
model fails to resolve for any harness, is skipped with a warning, and since it is not live its earlier copies are
pruned on every harness. All harness renders of an agent still complete before any of its copies is written, so a
failure never updates some harnesses and leaves others stale.

## Concurrent writes and recovery (decision:agent-ready-operation/write-recovery)

**Decider:** product owner

Nothing excludes one projection run from another, as in the reference tool, and no transaction spans the harnesses.
Agent copies are written through the component runtime's file port, by its locked update or its locked replace; skill
links and copied skills change by single renames, a copied skill built beside its destination and swapped into place, or
on a filesystem that cannot swap renamed aside and in, rather than deleted and then copied. These are hardening no
caller can observe on a run that completes, so none is a registered deviation (`decision:visible-gap-policy`). They
cover the process stopping, not a crash of the host: no directory is synced. A run that stops partway leaves what the
next run repairs.

## Legacy context shim (decision:agent-ready-operation/legacy-shim)

**Decider:** product owner

The binary never touches `CLAUDE.winter.md`, the root file an older Winter generated. The reference tool deletes it on
every `ws init` and reports the removal, without reading it; the file is no longer in use, so that cleanup is dropped
rather than kept or moved to migration, and the difference is a registered deviation. A workspace that still has one
deletes it by hand.

## Agent names (decision:agent-ready-operation/agent-names)

**Decider:** product owner

An agent whose resolved name, file stem included, holds `/` or `\`, or is `.` or `..`, fails to parse: it is skipped
with a parse warning and its earlier copies are pruned, under `decision:agent-ready-operation/last-good-policy`, so no
copy is written outside its harness directory. The reference tool writes `<prefix>-<name>` as given, so this is a
registered deviation, alongside the prefix refusal of
`decision:agent-ready-operation/extension-declarations/manifest-policy`.

## Execution policy (decision:agent-ready-operation/execution-policy)

**Decider:** Workspace engineering and the product owner

Hooks, doctor probes, and lint checks run as the reference tool runs them: the parent environment and standard input
inherited, no output limit, and no timeout, under `decision:visible-gap-policy`. Standard input is closed only where the
reference tool closes it, for an init run started inside the dashboard.
`epic:agent-ready-operation/executable-extensions` starts these programs and
`epic:agent-ready-operation/workspace-diagnostics` and `epic:agent-ready-operation/context-quality` report what they
return, so the policy is the initiative's; its per-seam rows are the executable-extensions invocation contract's. An
environment lookup's limits are `decision:running-environments/scope-environment/lookup-execution-policy`'s.

## Activation state and concurrent changes (decision:agent-ready-operation/activation-ownership)

**Decider:** Workspace engineering and the product owner

No activation record is kept, as in the reference tool: each `ws init` recomputes the adopted set from configuration and
prunes projected artifacts by live prefix. As in the reference tool, `ws prune` removes broken symlinks in
`.claude/skills`, `.claude/agents`, and `.codex/skills`, and the rendered agent copies of an extension no longer
declared while its exclude block remains, by that block's agent globs; the next `ws init` strips the block, after which
those copies, like its OpenCode skill copies, stay until removed by hand.

## Reconciliation report (decision:agent-ready-operation/reconciliation-report)

**Decider:** product owner

Each `ws init` reports its changes to the extension set artifact by artifact: a projected skill, agent copy, generated
context file, or exclude block is reported when the run creates, updates, or removes it by pruning or retraction, or
refuses to write it because its destination is not Winter's. An artifact left unchanged is not reported, so repeating an
unchanged run reports no extension changes. The reference tool instead prints an `extension installed` line for every
extension with skills on every run and prunes without a report, so this is a registered deviation. Which artifacts count
as Winter's, and so can be reported as removed or refused, follows `decision:agent-ready-operation/artifact-ownership`;
this decision adds no activation record.
