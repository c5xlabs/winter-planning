# Workspace release engineering requirements

For `epic:rust-adoption/workspace-release`.

## Repository-owned release automation (engineering:release-consumer)

The Workspace repository runs its own `cargo-dist` GitHub Actions workflow, release checks, and change-note tooling
under `decision:platform/release-automation/per-repo-release-tooling`. It publishes GitHub Releases under
`decision:platform/component-install/release-source`, with the tag, package, and binary version consistent under
`engineering:release-versions`. Serves `product:publish-workspace`.

## Fork publication (engineering:fork-publication)

A public fork runs the same tag workflow as production, with the fork as the sole release repository under
`decision:platform/component-install/workspace-rehearsal`. Serves `product:rehearse-workspace-release`.

Acceptance:

- Only `c5xlabs/winter-workspace` explicitly identified as a non-fork can publish official releases. Reject publication
  under that name if fork status is true or unknown, even for a candidate.
- Reject a stable tag on a fork or a mismatch between the workflow repository and the package repository before
  publication. The pre-transfer upstream cannot publish.
- Use the fork's own workflow permissions. Verify the published downloads, checksums, formula URLs and attestations
  against the fork, tagged commit and announcing run. No production credentials or tap writes are needed.
- Only an official candidate with a successful verification run in the official repository counts for promotion.

## Component packages (engineering:artifact-completeness)

Before publication, the workflow verifies each target's archive and SHA-256 checksum against
`engineering:platform/release-automation/release-asset-layout`. The archive includes `winter-workspace` and the static
`component.toml` required by `decision:platform/component-install/component-manifest` so the launcher can install it.
Serves `product:publish-workspace` and `product:complete-workspace-install`.

## Clean installation smoke test (engineering:compatibility-evidence)

On each supported target, one smoke test exercises the published package in a clean environment with only a compatible
`winter` launcher and the declared runtime prerequisites. Serves `product:complete-workspace-install` and
`product:rehearse-workspace-release`.

Acceptance:

- Start with an empty, isolated version cache and a disposable workspace selecting the published version.
- Run `winter install workspace <version>` and verify the selection is unchanged.
- For a fork, set `WINTER_WORKSPACE_RELEASE_REPO` on that command alone. Verify the reported repository and isolated
  cache home, compare the installed binary with the verified fork archive, and run from that home. The ordinary cache
  must stay empty. An official install uses the launcher's default repository and ordinary cache.
- Run help and version through both entry points, check the reported Workspace version against the release, and open the
  bundled context through `winter workspace`.
