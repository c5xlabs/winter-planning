# Extension declaration engineering requirements

For `epic:agent-ready-operation/extension-declarations`.

## What already holds

`engineering:domain-io-boundaries` keeps reading declarations apart from acting on them: resolving the set and loading a
manifest write nothing and start no program. Configuration merging belongs to
`epic:parallel-workspaces/workspace-configuration`; repository refs and locks belong to
`epic:parallel-workspaces/reproducible-inputs`, not a second extension installation database. The manifest format and
the adoption modes are `decision:agent-ready-operation/extension-declarations/manifest-policy` and
`decision:agent-ready-operation/extension-declarations/adoption-policy`.

## Explicit contribution provenance (engineering:contribution-provenance)

Resolved declarations carry repository kind, stable owner, source, configured overrides, and effective eligibility
explicitly. Activation, inspection, and dispatch evaluate the same rules for a configuration snapshot. Serves
`product:extension-inventory` and `product:extension-activation`.

## Manifest validation boundary (engineering:manifest-validation)

The declaration contract distinguishes absence, invalid values, and deliberate opt-out. Path-bearing declarations and
namespace components are validated before projection or execution, including resolved symlink escapes, which is a
registered deviation under `decision:agent-ready-operation/extension-declarations/manifest-policy`; unknown keys, the
removed provider keys, and the scope at which each kind of invalid content fails follow that decision. Serves
`product:extension-inventory`.
