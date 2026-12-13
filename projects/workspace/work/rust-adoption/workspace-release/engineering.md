# Workspace release engineering requirements

For `epic:rust-adoption/workspace-release`.

## Repository-owned release automation (engineering:release-consumer)

The Workspace repository runs its own `cargo-dist` GitHub Actions workflow, release checks, and change-note tooling
under `decision:platform/release-automation/per-repo-release-tooling`. It publishes GitHub Releases under
`decision:platform/component-install/release-source`, with the tag, package, and binary version consistent under
`engineering:release-versions`. Serves `product:publish-workspace`.

## Component packages (engineering:artifact-completeness)

Before publication, the workflow verifies each target's archive and SHA-256 checksum against
`engineering:platform/release-automation/release-asset-layout`. The archive includes `winter-workspace` and the static
`component.toml` required by `decision:platform/component-install/component-manifest` so the launcher can install it.
Serves `product:publish-workspace` and `product:complete-workspace-install`.

## Clean installation smoke test (engineering:compatibility-evidence)

On each supported target, one smoke test exercises the published package in a clean environment with only a compatible
`winter` launcher and the declared runtime prerequisites. Serves `product:complete-workspace-install`.

Acceptance:

- Start with an empty, isolated version cache and a disposable workspace selecting the published version.
- Run `winter install workspace <version>` and verify the selection is unchanged.
- Run help and version through both entry points, check the reported Workspace version against the release, and open the
  bundled context through `winter workspace`.
