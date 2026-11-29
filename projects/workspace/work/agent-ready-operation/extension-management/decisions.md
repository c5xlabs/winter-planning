# Extension management decisions

## Manifest compatibility (decision:agent-ready-operation/extension-management/manifest-policy)

**Decider:** Workspace and extension-contract engineering

`winter-ext.toml` keeps the reference tool's format, except that a manifest declaring `[provides]`, `[implements]`,
`orchestrate_services`, `[[service]]`, or `[provision]` fails to load, so an old provider extension's hooks cannot run
beside the built-in providers of `decision:builtin-service-providers`, and handlers that
`decision:workspace-provision-handlers` removes are refused rather than skipped. Other unknown keys are ignored, and
each kind of invalid content fails at the scope the extension manifest spec states. A `[hooks]` that is not a table
fails the manifest load, where the reference tool crashes every reader with an uncaught error; this is a registered
deviation, and a falsy non-table (`[]`, `""`, `false`, `0`) is read as no hooks, as in the reference tool. A
`skills_dir` or `agents_dir` that is absolute, has a `..` segment, or resolves outside the checkout through a symlink,
and a resolved prefix that is not a string, is empty, `.`, `..`, or contains `/` or `\`, also fail the manifest load;
this is a registered deviation, as the reference tool checks only hook, doctor, and lint script paths and uses these as
written.

## Adoption and enablement policy (decision:agent-ready-operation/extension-management/adoption-policy)

**Decider:** product owner and Workspace engineering

Adoption is one workspace-wide mode, `adopt_extensions` (`winter` by default, `all`, or `none`), plus
`extension =
false` on a repository entry, as in the reference tool. The mode gates projection, hooks, context, and
checks; it does not gate the dependency graph.

## Activation state and concurrent changes (decision:agent-ready-operation/extension-management/activation-ownership)

**Decider:** Workspace engineering and the product owner

No activation record is kept, as in the reference tool: each `ws init` recomputes the adopted set from configuration and
prunes projected artifacts by live prefix. As in the reference tool, `ws prune` removes broken symlinks in
`.claude/skills`, `.claude/agents`, and `.codex/skills`, and the rendered agent copies of an extension no longer
declared while its exclude block remains, by that block's agent globs; the next `ws init` strips the block, after which
those copies, like its OpenCode skill copies, stay until removed by hand.

## Reconciliation report (decision:agent-ready-operation/extension-management/reconciliation-report)

**Decider:** product owner

Each `ws init` reports its changes to the extension set artifact by artifact: a projected skill, agent copy, generated
context file, or exclude block is reported when the run creates, updates, or removes it by pruning or retraction, or
refuses to write it because its destination is not Winter's. An artifact left unchanged is not reported, so repeating an
unchanged run reports no extension changes. The reference tool instead prints an `extension installed` line for every
extension with skills on every run and prunes without a report, so this is a registered deviation. Which artifacts count
as Winter's, and so can be reported as removed or refused, follows
`decision:agent-ready-operation/harness-projection/artifact-ownership`; this decision adds no activation record.

## Generated context retention (decision:agent-ready-operation/extension-management/context-file-retention)

**Decider:** product owner

A run that renders no row for `AGENTS.winter.md` leaves the file as it was; it is removed by hand. The reference tool
deletes it and reports `agents_winter_removed` whenever any declared repository is left but none renders a row, such as
an `extension = false` entry or a standalone without a manifest under `winter`; this is a registered deviation. With
`adopt_extensions = "none"`, or with no repository left, the file is kept, as in the reference tool.
