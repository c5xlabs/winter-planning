# Extension declaration decisions

## Manifest compatibility (decision:agent-ready-operation/extension-declarations/manifest-policy)

**Decider:** product owner, with Workspace and extension-contract engineering

`winter-ext.toml` keeps the reference tool's format, except that a manifest declaring `[provides]`, `[implements]`,
`orchestrate_services`, `[[service]]`, or `[provision]` fails to load, so an old provider extension's hooks cannot run
beside the built-in providers of `decision:builtin-service-providers`, and handlers that
`decision:workspace-provision-handlers` removes are refused rather than skipped. Other unknown keys are ignored, and
each kind of invalid content fails at the scope the extension manifest spec states. A `[hooks]` that is not a table
fails the manifest load, where the reference tool crashes every reader with an uncaught error; this is a registered
deviation, and a Python-falsy non-table (such as `[]`, `""`, `false`, `0`, `0.0`) is read as no hooks, as in the
reference tool. A `skills_dir` or `agents_dir` that is absolute, has a `..` segment, or resolves outside the checkout
through a symlink, and a resolved prefix that is not a string, is empty, `.`, `..`, or contains `/` or `\`, also fail
the manifest load; this is a registered deviation, as the reference tool checks only hook, doctor, and lint script paths
and uses these as written.

## Adoption and enablement policy (decision:agent-ready-operation/extension-declarations/adoption-policy)

**Decider:** product owner and Workspace engineering

Adoption is one workspace-wide mode, `adopt_extensions` (`winter` by default, `all`, or `none`), plus
`extension = false` on a repository entry, as in the reference tool. The mode gates projection, hooks, context, and
checks; it does not gate the dependency graph.
