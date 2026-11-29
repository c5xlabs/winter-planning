# Extension management requirements

For `epic:agent-ready-operation/extension-management`.

## Identify installed contributions (product:extension-inventory)

An engineer can tell which repositories act as extensions and where their contributions come from.

Acceptance:

- `ws status --json` lists by name, from configuration alone, every standalone not opted out with `extension = false`,
  whatever `adopt_extensions` or manifest presence, and no project extension, as in the reference tool; no further
  inventory of identity, source, or prefix is shown.
- Standalone extensions and project-repository extensions are discoverable; a project extension's contribution source is
  its designated source checkout, not an arbitrary feature worktree.
- A repository declared as both standalone and project is one extension, checked out from the standalone entry without a
  warning, as in the reference tool: `extension = false` on either entry opts it out, and the project entry fills a
  `load` or `entry` the standalone entry leaves unset; removing the standalone declaration lets the project entry take
  over.
- Manifest declarations cover context load, skill/agent roots, hooks, checks, dependencies, and excludes without running
  those contributions; a removed provider or provision key is reported as removed, under
  `decision:agent-ready-operation/extension-management/manifest-policy`.
- A manifest that fails to load is never read as an empty, valid manifest: each reader reports the error or skips that
  extension as the extension manifest spec's failure handling states, as in the reference tool, and a malformed
  `[excludes]` fails the run.

## Separate acquisition and activation (product:extension-activation)

An engineer can keep a repository installed while choosing whether it supplies agent or executable capabilities.
`decision:agent-ready-operation/extension-management/adoption-policy` owns the adoption policy and defaults.

Acceptance:

- Repositories opted out of extension behavior remain available for repository operations and selected-ref management.
- Manifest-based adoption, explicit adoption of a manifest-less standalone, context-only adoption, and extension opt-out
  are distinguishable choices; permissive adoption does not silently activate unrelated contribution kinds.
- Project repositories without a manifest can supply explicitly requested context without thereby supplying hooks,
  checks, skills, or agents.
- A project repository declared `nested = true` is never an extension, as in the reference tool and the configuration
  model; the nested workspace's own repositories are adopted by its own run.
- The effective policy applies consistently to every consumer.
- Installation or revision changes do not implicitly authorize lifecycle execution; acquisition safety remains with
  `epic:parallel-workspaces/workspace-bootstrap` and ref safety with `epic:parallel-workspaces/reproducible-inputs`.

## Reconcile a changed extension set (product:extension-reconciliation)

An engineer can repeat activation after changing declarations without accumulating unexplained active contributions or
losing unrelated work.

Acceptance:

- Each run reports every projected artifact it created, updated, removed, or refused, and nothing it left unchanged,
  under `decision:agent-ready-operation/extension-management/reconciliation-report`; repeating an unchanged run reports
  no extension changes.
- After an add or an `extension = false` opt-out, that report shows which contributions were added and which withdrawn.
  Removing an extension or changing its prefix withdraws nothing, since no live extension claims the old prefix;
  `ws prune` removes its broken skill and agent symlinks, and its rendered agent copies only until the next `ws init`
  strips its exclude block; its OpenCode skill copies, and agent copies left past that run, stay until removed by hand,
  as in the reference tool, under `decision:agent-ready-operation/extension-management/activation-ownership`.
- Setting `adopt_extensions = "none"` leaves every projected skill, agent copy, exclude block, and generated context
  file in place, as in the reference tool; workspace skills are still projected.
- Disabling context alone does not disable other contributions; disabling an extension does not delete its repository,
  writable assets, or external resources without separately authorized work.
- Unreadable or missing declarations do not authorize guessed cleanup. An extension whose manifest fails to load still
  delivers its context under its repository kind's default load mode, as in the reference tool, with the load error
  reported.
- Unrelated authored configuration and instructions survive reconciliation; artifact cleanup follows the ownership
  policy of `epic:agent-ready-operation/harness-projection`.

## Supply declarations to their owners (product:declared-contributions)

An engineer uses extension-declared checks, context, dependencies, and runtime contributions through the surfaces used
for workspace-owned declarations.

Acceptance:

- Context delivery selects the first existing configured entry candidate, reports an explicitly requested missing entry,
  and distinguishes eager, lazy, and suppressed delivery through `epic:agent-ready-operation/harness-projection`.
- A project extension does not eagerly inject the source checkout as if it were the agent's active feature worktree.
- Dependency declarations are visible to `epic:agent-ready-operation/dependency-graph` and checkout-scoped quality
  checks; declaring a dependency does not automatically acquire or execute it.
- Doctor/lint scripts reach their owning command families with the same effective identity and eligibility used by
  activation.
- Workspace-authored skills remain a distinct source and namespace, even when extension adoption is disabled.

## Keep extension assets local (product:extension-assets)

An engineer can configure an installed extension without editing its source or accidentally committing machine-local
assets.

Acceptance:

- The resolved writable configuration/asset location is passed consistently to executable contributions; it is distinct
  from the extension source location and honors supported workspace overrides.
- Shared settings, personal overlays, generated artifacts, and machine-local state remain distinguishable.
- Extension-declared workspace excludes are validated and applied as a whole; an invalid declaration does not hide the
  workspace root or partially install exclusion rules.
- Excludes preserve unrelated rules and tracked ignore files; removing declarations removes only their owned rules.
- Artifact-kind excludes follow `epic:agent-ready-operation/artifact-space`, without creating directories during lookup
  or applying workspace ignores to locations outside the workspace.
