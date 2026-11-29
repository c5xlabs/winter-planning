# Extension management engineering requirements

For `epic:agent-ready-operation/extension-management`.

## What already holds

`engineering:domain-io-boundaries` separates declarations from effects, and `engineering:concurrent-state-safety`
protects authoritative changes. Configuration merging belongs to `epic:parallel-workspaces/workspace-configuration`;
repository refs and locks belong to `epic:parallel-workspaces/reproducible-inputs`, not a second extension installation
database.

## Explicit contribution provenance (engineering:contribution-provenance)

Resolved declarations carry repository kind, stable owner, source, configured overrides, and effective eligibility
explicitly; context generation alone chooses a project's routing row from a path beneath `projects/`, as in the
reference tool, so a standalone configured there renders as a project. Activation, inspection, and dispatch evaluate the
same rules for a configuration snapshot. Serves `product:extension-inventory` and `product:extension-activation`.

## Manifest validation boundary (engineering:manifest-validation)

The declaration contract distinguishes absence, invalid values, and deliberate opt-out. Path-bearing declarations and
namespace components are validated before projection or execution, including resolved symlink escapes, which is a
registered deviation under the manifest-policy decision below; unknown keys, the removed provider keys, and the scope at
which each kind of invalid content fails follow `decision:agent-ready-operation/extension-management/manifest-policy`.
Serves `product:extension-inventory` and `product:declared-contributions`.

## Reconciliation authority (engineering:activation-transitions)

Activation reconciles by live prefix under `decision:agent-ready-operation/harness-projection/artifact-ownership`, with
no record of earlier ownership, and never from a malformed manifest's defaults. An incomplete transition remains
diagnosable, and concurrent runs follow `decision:agent-ready-operation/harness-projection/write-recovery`. Serves
`product:extension-reconciliation`.

## Exclude containment (engineering:exclude-authority)

Declared excludes reject negation, traversal, leading home, drive, and UNC forms, newline, carriage return, and NUL, and
workspace-root matches, as the extension manifest spec states. Artifact-kind paths are normalized and literal path
metacharacters escaped. Managed edits preserve text outside owned blocks; a begin marker without its end runs to end of
file, as in [managed-content.md](../../../delivered/parallel-workspaces/workspace-bootstrap/spec/managed-content.md) and
the reference tool. Serves `product:extension-assets`.
