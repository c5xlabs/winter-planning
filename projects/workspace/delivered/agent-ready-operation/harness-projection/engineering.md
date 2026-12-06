# Harness projection engineering requirements

For `epic:agent-ready-operation/harness-projection`.

## What already holds

`engineering:concurrent-state-safety` governs accepted updates and recoverable writes. Built-in framework topics and the
eager safety text belong to `epic:agent-ready-operation/context-navigation`, and the generated context file to
`epic:agent-ready-operation/extension-management`; the resolver in `epic:agent-ready-operation/agent-model-resolution`
is independent of installed artifacts, avoiding a dependency cycle.

## Destination authority before mutation (engineering:projection-authority)

Projection relies on the manifest load's checks of source directories and prefix under
`decision:agent-ready-operation/extension-declarations/manifest-policy` (a registered deviation) and keeps every
destination inside its harness directory by name: a validated prefix, an agent name that fails to parse when unsafe
(`decision:agent-ready-operation/agent-names`), and skill names taken from directory entries. A harness directory that
is itself a symbolic link is followed, as in the reference tool. Prefix ownership follows
`decision:agent-ready-operation/artifact-ownership` and the reference tool's prefix collision checks. Symlinks are
inspected without writing through them; legacy agent-link replacement cannot modify its canonical target. Serves
`product:projection-ownership`.

## Reconciliation by live prefix (engineering:projection-transitions)

Projection and retraction reconcile by live prefix under `decision:agent-ready-operation/artifact-ownership`, with no
record of earlier ownership, and never from a malformed manifest's defaults. An incomplete transition remains
diagnosable, and concurrent runs follow `decision:agent-ready-operation/write-recovery`. Serves
`product:projection-reconciliation`.

## Reproducible transformation (engineering:projection-equivalence)

Installation and inspection share naming, source selection, transforms, and expected-content semantics, including
OpenCode's installed skill name and inherited effort omission. Relative symlink targets remain relocatable with the
workspace where applicable, and unchanged output produces no timestamp churn. Serves `product:skill-discovery`,
`product:agent-discovery`, and `product:projection-drift`.

## Render preflight and write accounting (engineering:projection-failure-accounting)

All requested vendor renders for an agent complete before its first write; render preflight is not represented as a
filesystem transaction. Copy replacement is atomic and interruption leaves what a repeated run repairs, and a malformed
agent source withdraws its earlier copies under `decision:agent-ready-operation/last-good-policy`. Serves
`product:projection-recovery`.

Acceptance:

- Failure injection covers the first and later vendor writes, and copied-skill replacement.
- Repeated repair does not write through source links or erase destinations outside live prefixes.
- Competing processes, not only concurrent tasks in one process, never leave a torn artifact or a half-copied skill,
  under `decision:agent-ready-operation/write-recovery`.
