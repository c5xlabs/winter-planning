# Extension management requirements

For `epic:agent-ready-operation/extension-management`.

## Reconcile a changed extension set (product:extension-reconciliation)

An engineer can repeat activation after changing declarations without accumulating unexplained exclude rules or context
rows, or losing unrelated work.

Acceptance:

- Each run reports every exclude block and generated context file it created, updated, or removed, and nothing it left
  unchanged, under `decision:agent-ready-operation/reconciliation-report`; repeating an unchanged run reports no
  extension changes.
- After an add or an `extension = false` opt-out, that report shows the extension's exclude block and context row added
  or withdrawn, except that withdrawing the last row leaves the generated context file as it was, under
  `decision:agent-ready-operation/extension-management/context-file-retention`; it is removed by hand. An opted-out
  standalone's block keeps its path line alone. Removing an extension's entry removes its block, as the workspace
  exclude file drops a block no eligible repository names.
- Setting `adopt_extensions = "none"` leaves every exclude block and generated context file in place, as in the
  reference tool.
- Disabling context alone does not disable other contributions; disabling an extension does not delete its repository,
  writable assets, or external resources without separately authorized work.
- Unreadable or missing declarations do not authorize guessed cleanup. An extension whose manifest fails to load still
  delivers its context under its repository kind's default load mode, as in the reference tool, with the load error
  reported.
- Unrelated authored configuration, exclude rules outside Winter's blocks, and authored instructions survive
  reconciliation.

## Supply declarations to their owners (product:declared-contributions)

An engineer gets an extension's declared context through the same generated context file as workspace-owned
declarations.

Acceptance:

- Context delivery selects the first existing configured entry candidate and reports an explicitly requested missing
  entry.
- Rows render eager, lazy, or as a project path template from the entry's `load`, then the manifest's, then the
  repository kind's default, as in the reference tool; a project extension is routed to the env's worktree and never
  eagerly injects its source checkout as if it were the agent's active feature worktree.

## Keep extension assets local (product:extension-assets)

An engineer can configure an installed extension without editing its source or accidentally committing machine-local
assets.

Acceptance:

- Extension-declared workspace excludes are applied as a whole; an invalid declaration does not hide the workspace root
  or partially install exclusion rules, and a malformed `[excludes]` fails the `ws init` run.
- Removing declarations removes only the lines they owned.
- Artifact-kind excludes resolve each kind as the `[space]` table places it, without creating directories during lookup
  or applying workspace ignores to locations outside the workspace.

## Deliver the correct context entry point (product:harness-context-entry)

An agent receives the workspace's essential safety guidance and a route to the relevant context without replacing
project-owned instructions.

Acceptance:

- Updating generated context leaves authored `AGENTS.md`, the supported Claude shim, optional local instructions, and
  unrelated harness configuration intact.
- The legacy `CLAUDE.winter.md` is neither written nor removed, under `decision:agent-ready-operation/legacy-shim`.
