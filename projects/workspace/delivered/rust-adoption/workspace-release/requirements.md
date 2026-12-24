# Workspace release requirements

For `epic:rust-adoption/workspace-release`.

## Publish Workspace independently (product:publish-workspace)

A maintainer can publish a Workspace version from its own repository without coordinating a release of another product.
The release follows `product:platform/release-automation/shared-release-path`.

Acceptance:

- Maintainers can publish an official candidate and promote its verified source to a stable release.
- Each release provides a prebuilt archive and checksum for every supported target.
- Release notes identify breaking changes and any steps users must take when upgrading.

## Rehearse a release before transfer (product:rehearse-workspace-release)

Before the repository moves, a maintainer can publish a real candidate on a public fork and try it with a released
launcher under `decision:platform/component-install/workspace-rehearsal`.

Acceptance:

- The fork publishes a prerelease with the same packages and checks as an official candidate. Its release page names the
  fork and shows how to install and run that exact candidate without fetching an official build on a cache miss.
- On every supported target, the maintainer can see which build was installed and whether it ran directly and through
  `winter workspace`. A missing or incorrect fork package fails the rehearsal even if an official build exists.
- The rehearsal leaves official releases, cached builds and selections alone. It cannot publish a stable version or
  qualify a candidate for promotion in the official repository.

## Obtain the complete component (product:complete-workspace-install)

An engineer can install the version a project selects and use it with only the documented runtime prerequisites.

Acceptance:

- `winter install workspace <version>` fetches the published release without changing the project's selection.
- With that version selected, `winter workspace` and the installed `winter-workspace` executable report the same
  Workspace version.
- The package includes the matching built-in context and first-party providers.
