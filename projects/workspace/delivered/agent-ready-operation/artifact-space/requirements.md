# Artifact space requirements

For `epic:agent-ready-operation/artifact-space`.

## Resolve an artifact destination (product:artifact-destination)

A tool can ask where an artifact kind belongs and capture the answer, without the workspace preparing anything.

Acceptance:

- `winter space KIND` prints one absolute directory on one line and exits 0; there is no fixed catalog of kinds, so an
  unconfigured kind resolves to `<root>/KIND`.
- The command creates no directory, writes no file, runs no extension program, and makes no repository change; the
  printed directory need not exist.
- A configuration that cannot be loaded ends the command with the ordinary configuration error and nothing on stdout.

## Configure shared and personal locations (product:artifact-location-overrides)

An engineer can move the root or redirect one kind without changing the tools that ask.

Acceptance:

- The root is `[space] root`, `.winter` by default, and a relative root is taken from the workspace root.
- `[space.kinds]` maps a kind to a directory; a relative one is taken from the root, and an absolute or `~`-relative
  root or kind can place artifacts outside `.winter` and outside the workspace.
- A `[space]` in `config.local.toml` replaces the shared `[space]` whole, kinds included, as configuration layering
  gives it.
- The printed path is joined as written: `.` segments, repeated `/`, and a trailing `/` drop out, `..` stays, and no
  symbolic link is resolved, as `decision:agent-ready-operation/artifact-space/path-normalization` sets.

## Keep kinds distinct from paths (product:artifact-kind-safety)

A caller names one artifact bucket, never a path that reaches an unrelated directory.

Acceptance:

- A kind starts with an ASCII letter or digit and continues with letters, digits, `.`, `_`, or `-`; anything else,
  including an empty kind, a `/`, a leading `.`, and a trailing line break, is refused on stderr with a message naming
  the kind, exit 1, and nothing on stdout, as `decision:agent-ready-operation/artifact-space/kind-line-break` sets.
- A configured absolute or `~`-relative directory is trusted as written; the kind rule binds only the command-line
  operand.

## Separate finding a path from maintaining it (product:artifact-materialization-ownership)

An engineer can resolve a destination without implying that Workspace owns what is already there.

Acceptance:

- Callers decide when to create and write the directory and whether its contents are tracked or excluded.
- Resolving a kind neither cleans its contents nor registers the directory for later deletion.
