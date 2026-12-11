# Context quality decisions

## Built-in check inputs (decision:agent-ready-operation/context-quality/builtin-checks)

**Decider:** product owner

The built-in checks keep the reference tool's function where their inputs still exist. The dependency check reads the
graph in-process, so the reference's failure when `WINTER_CLI` is unset, and its skip of every built-in check when the
bundled script is missing, cannot happen. The service-reference check reads only the text of the workspace's
`.winter/config.toml`, never `config.local.toml` or an extension manifest, and the built-in providers' catalog, as
`decision:workspace-provision-handlers` and `decision:builtin-service-providers` leave nothing else to read.

## Default scope from the working directory (decision:agent-ready-operation/context-quality/cwd-default)

**Decider:** product owner

As in the reference tool, `winter lint` with no scope checks the feature environment holding the caller's working
directory, and every environment outside one, and `--changed` checks the repository there. An author running lint from
inside the environment they are editing expects that environment, and `product:target-patterns` names these bare-name
scopes as its exception.

## Changed-set evidence (decision:agent-ready-operation/context-quality/changed-evidence)

**Decider:** product owner

As in the reference tool, a failed `git status` counts as no working-tree changes, and with no upstream and no
`origin/<main_branch>` only working-tree changes are checked, both silently. A missing upstream is the normal state of a
new local branch, and refusing there would block the common case; this is the one place lint accepts a narrower check
than asked, an exception to the initiative's stance that a missing observation proves nothing.

## Check-source precedence (decision:agent-ready-operation/context-quality/check-source-precedence)

**Decider:** product owner

As in the reference tool, the content checked, its exemptions, and the `requires` the dependency check compares against
come from the checkout being checked, while lint programs run from each extension's source checkout or standalone clone
and the graph is read from the source checkouts.

## Contributor accounting (decision:agent-ready-operation/context-quality/contributor-accounting)

**Decider:** product owner

As in the reference tool, `contributors` counts one per outcome: one for each built-in check, one for the workspace's
lint programs when declared, and one for each extension with lint programs or a manifest that failed to load.

## Ignore failure severity (decision:agent-ready-operation/context-quality/ignore-failure-severity)

**Decider:** product owner

As in the reference tool, an unreadable `winter-ext.toml` or configuration file is a failing `lint-ignore` finding, and
an unknown key, a wrong type, an empty pattern, an unknown repository name, or a stale rule is a warning; anything
unusable suppresses nothing.
