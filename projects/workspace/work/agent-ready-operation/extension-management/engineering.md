# Extension management engineering requirements

For `epic:agent-ready-operation/extension-management`.

## What already holds

`engineering:domain-io-boundaries` separates declarations from effects, and `engineering:concurrent-state-safety`
protects authoritative changes. The extension set, the adoption gate, and the manifest that activation reads are
`epic:agent-ready-operation/extension-declarations`', under its
`engineering:agent-ready-operation/extension-declarations/contribution-provenance` and
`engineering:agent-ready-operation/extension-declarations/manifest-validation`. Configuration merging belongs to
`epic:parallel-workspaces/workspace-configuration`; repository refs and locks belong to
`epic:parallel-workspaces/reproducible-inputs`, not a second extension installation database.

Personal overlays under `.winter/config/` are kept out of git by the `winter-config` block, and rules outside Winter's
blocks and tracked ignore files are preserved, as the delivered
[managed-content.md](../../../delivered/parallel-workspaces/workspace-bootstrap/spec/managed-content.md) gives. The
eager safety text reaches every harness through `agents_md::refresh` and
`epic:agent-ready-operation/context-navigation`'s eager text, delivered with
`epic:parallel-workspaces/workspace-bootstrap`; this epic changes neither.

## Reconciliation authority (engineering:activation-transitions)

Exclude blocks and the generated context file are recomputed from the configuration snapshot on every run, with no
record of earlier ownership, and never from a malformed manifest's defaults, except that a context row renders at its
repository kind's default load; a run that stops partway leaves what the next run repairs. The context file alone
chooses a project's routing row from a path beneath `projects/`, as in the reference tool, so a standalone configured
there renders as a project. Serves `product:extension-reconciliation` and `product:declared-contributions`.

## Exclude containment (engineering:exclude-authority)

Declared paths arrive validated under `engineering:agent-ready-operation/extension-declarations/manifest-validation`; a
space kind resolving to the workspace root is refused here. Artifact-kind paths are normalized and literal path
metacharacters escaped. Managed edits preserve text outside owned blocks; a begin marker without its end runs to end of
file, as in [managed-content.md](../../../delivered/parallel-workspaces/workspace-bootstrap/spec/managed-content.md) and
the reference tool. Serves `product:extension-assets`.

## Context file boundaries (engineering:context-write-authority)

Context generation edits only its generated file and preserves authored entry points and local instructions. Malformed
declarations never broaden eager imports. With `adopt_extensions = "none"`, or when no row renders, context generation
changes nothing, under `decision:agent-ready-operation/extension-management/context-file-retention`. Serves
`product:harness-context-entry`.
