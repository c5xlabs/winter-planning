# Extension declaration requirements

For `epic:agent-ready-operation/extension-declarations`.

## Identify installed contributions (product:extension-inventory)

Every command that reads extensions resolves the same repositories, each read from its designated source.

Acceptance:

- `ws status --json` lists by name, from configuration alone, every standalone not opted out with `extension = false`,
  whatever `adopt_extensions` or manifest presence, and no project extension, as in the reference tool; no further
  inventory of identity, source, or prefix is shown.
- The resolved set holds standalone and project-repository extensions alike; a project extension's contribution source
  is its source checkout, never a feature worktree.
- A repository declared as both standalone and project is one extension, checked out from the standalone entry without a
  warning, as in the reference tool: `extension = false` on either entry opts it out, and the project entry fills a
  `load` or `entry` the standalone entry leaves unset; removing the standalone declaration lets the project entry take
  over.
- Manifest declarations cover context load, skill/agent roots, hooks, checks, dependencies, and excludes, and are read
  without running those contributions; a manifest declaring a removed provider or provision key fails to load with an
  error naming the key, under `decision:agent-ready-operation/extension-declarations/manifest-policy`.
- A manifest that fails to load is never read as an empty, valid manifest: each failure is a typed error, a malformed
  `[excludes]` its own kind, and what a reader does with it is the reader's epic's.

## Separate acquisition and activation (product:extension-activation)

An engineer can keep a repository installed while choosing whether it supplies agent or executable capabilities.
`decision:agent-ready-operation/extension-declarations/adoption-policy` owns the adoption policy and defaults.

Acceptance:

- Repositories opted out of extension behavior remain available for repository operations and selected-ref management.
- Manifest-based adoption, explicit adoption of a manifest-less standalone, context-only adoption, and extension opt-out
  are distinguishable choices; permissive adoption does not silently activate unrelated contribution kinds.
- A project repository without a manifest that asks for context is adopted for context alone: the adoption gate answers
  no for its hooks, checks, skills, and agents.
- A project repository declared `nested = true` is never an extension, as in the reference tool and the configuration
  model; the nested workspace's own repositories are adopted by its own run.
- Execution is authorized only by the repository's declaration and `adopt_extensions`, as in the reference tool: a
  repository whose checkout gains a `winter-ext.toml` becomes an extension on the next run unless its entry sets
  `extension = false`. Acquisition safety remains with `epic:parallel-workspaces/workspace-bootstrap` and ref safety
  with `epic:parallel-workspaces/reproducible-inputs`.
