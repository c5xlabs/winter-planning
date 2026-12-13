# Python package engineering requirements

For `epic:winter-rebrand/python-package`.

## One import identity (engineering:namespace-integrity)

For `product:build-identity`, migrate the active Python source tree and every consumer as one mechanical change under
`decision:winter-rebrand/python-names`. Keep the build independent of whether
`epic:monorepo-foundation/flat-project-layout` has moved the project.

Acceptance:

- Static imports, lazy targets, resource lookups, package discovery, type checks, architecture guards, test fixtures,
  mock consumers and Rust compile-time includes all resolve without a second import namespace.
- Isolated builds exclude the previous distribution and checkout from the runtime import path. Installed metadata,
  lockfiles and resource inventories agree; no second package owns the same executable.

## Compare behavior across the move (engineering:package-equivalence)

For `product:package-continuity`, limit generated differences to intentional names and build paths. Exclude service
configuration changes, schema revisions and behavior refactors from the namespace move.

Acceptance:

- Compare contracts, OpenAPI exports, embedded files and migration revision chains against a baseline from before the
  move. Any difference outside the declared rename set fails comparison.
- Historical readers still examine every applicable prior release. Old-wheel probes run against their installed code,
  even when the current checkout has moved.
- Sibling parity passes on both sides of the move. The release workflow can still assemble and verify the renamed
  distribution before the repository moves.
- Run the release and development entry points outside the checkout. Verify the CLI, worker and web paths using the
  built wheel, including the image that consumes it.
