# Python package engineering requirements

For `epic:winter-rebrand/python-package`.

## One import identity (engineering:namespace-integrity)

For `product:build-identity`, move the active Python source tree and its in-repository consumers to
`decision:winter-rebrand/python-names` in one mechanical change. Sibling repositories that import the package move to
the same namespace without an import fallback. The move applies to the repository layout current when it lands; it
neither waits for nor adds support for `epic:monorepo-foundation/flat-project-layout`. It carries the deprecated Python
`blizzard hub` and `blizzard runner` clients along unchanged, under `decision:winter-rebrand/compatibility`.

Acceptance:

- Static imports, lazy targets, resource lookups, package discovery, type checks, architecture guards, test fixtures,
  mock consumers and Rust compile-time includes all resolve without a second import namespace.
- Isolated builds exclude the previous distribution and checkout from the runtime import path. Installed metadata,
  lockfiles and resource inventories agree; no second package owns the same executable.
- The command contract keeps every `blizzard` command it had before the move and adds only the `winter-fleet` ones, none
  of them a Python live-client command.

## Compare behavior across the move (engineering:package-equivalence)

For `product:package-continuity`, limit generated differences to intentional names and build paths. Beyond the new
command, exclude service configuration changes, schema revisions and behavior refactors from the namespace move.

Acceptance:

- Compare contracts, OpenAPI exports, embedded files and migration revision chains against a baseline from before the
  move. Any difference outside the declared rename set fails comparison.
- Span names, trace attributes and instrumentation scopes are unchanged by the move; they change only under
  `decision:winter-rebrand/trace-break`.
- Each documented upgrade into an existing service environment leaves the renamed distribution as the only owner of
  every entry point and no previous import package installed.
- Historical readers still examine every applicable prior release. Old-wheel probes run against their installed code,
  even when the current checkout has moved.
- Sibling parity passes on both sides of the move. The release workflow can still assemble and verify the renamed
  distribution before the repository moves.
- Run the release and development entry points outside the checkout. Verify the CLI, worker and web paths using the
  built wheel, including the image that consumes it.
