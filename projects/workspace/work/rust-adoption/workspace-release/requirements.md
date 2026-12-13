# Workspace release requirements

For `epic:rust-adoption/workspace-release`.

## Publish Workspace independently (product:publish-workspace)

A maintainer can publish a Workspace version from its own repository without coordinating a release of another product.
The release follows `product:platform/release-automation/shared-release-path`.

Acceptance:

- Maintainers can publish a candidate and promote its verified source to a stable release.
- Each release provides a prebuilt archive and checksum for every supported target.
- Release notes identify breaking changes and any steps users must take when upgrading.

## Obtain the complete component (product:complete-workspace-install)

An engineer can install the version a project selects and use it with only the documented runtime prerequisites.

Acceptance:

- `winter install workspace <version>` fetches the published release without changing the project's selection.
- With that version selected, `winter workspace` and the installed `winter-workspace` executable report the same
  Workspace version.
- The package includes the matching built-in context and first-party providers.
