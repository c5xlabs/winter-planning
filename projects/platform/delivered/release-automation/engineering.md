# Winter release automation engineering requirements

For `epic:release-automation`.

## What already holds

- `engineering:release-versions` sets the version and tag rules every release follows.
- `engineering:cli-runtime-baseline` binds Platform, Workspace, and Rust Fleet CLIs to the target matrix and minimum
  systems this epic settles.

## Product release adoption (engineering:release-integration)

Each command-line product implements the release lifecycle in its own repository under
`decision:release-automation/per-repo-release-tooling`, following one written policy baseline and asset layout; the
platform's implementation is the first. Serves `product:shared-release-path` under `decision:shared-release-capability`
and `decision:release-policy-baseline`.

Acceptance:

- `c5xlabs/winter-context` holds, once, the release policy baseline under `decision:shared-release-governance`, the
  asset layout, and the checks every product release runs; product repositories cite it and do not restate the policy.
- A product's release checks are its own code with its own tests, and a test proves each failing check stops the release
  before anything is published, without live deployments or publishing credentials.
- A product's release needs no other product's repository, workflow, or credentials.
- Ordinary feature CI does not depend on the release pipeline or its credentials.

## Release asset layout (engineering:release-asset-layout)

Every release publishes its GitHub Release assets in one layout, the one `winter install` reads under
`decision:component-install/release-source`. The layout is `cargo-dist`'s default under
`decision:release-automation/release-automation`, held as a contract so a tooling setting or upgrade cannot change it
silently. Serves `product:shared-release-path`.

Acceptance:

- A release is tagged `v{version}`, with `{version}` the full version under `engineering:release-versions`.
- Each target has one archive named `{executable}-{target}.tar.xz`, with `{executable}` both the packaged crate's name
  and its executable's under `decision:release-automation/package-name`, and `{target}` the Rust target triple; Linux
  archives use the `x86_64-unknown-linux-musl` and `aarch64-unknown-linux-musl` triples.
- Each archive has a `{archive}.sha256` asset whose body begins with the archive's 64-character hex SHA-256.
- Each archive holds one top-level directory `{executable}-{target}/` containing the executable at its root, the
  license, and the third-party notices; a component's archive also holds the static `component.toml` declaring `handoff`
  and `executable` under `decision:component-install/component-manifest`, and the platform's own archive has none.
- The release workflow fails before publication when any asset name, format, or checksum deviates from the layout.
- A change to the layout is a breaking change for `winter install` and is made only together with a change to it.

## Release notes (engineering:release-notes)

A change a user would notice carries a change note committed in the same pull request, and a release's notes are
assembled from those notes, following the change-note model Blizzard delivered in its release engineering, under
`decision:release-policy-baseline`. Serves `product:shared-release-path`.

Acceptance:

- A change note records its kind (added, changed, deprecated, removed, fixed, or security) and a short description; a
  breaking change also carries an upgrade note.
- A pull-request check fails when a change that needs a note has none.
- The assembled release notes list upgrade notes first, then the notes by kind, with the commit log as a collapsed
  appendix.
- A stable release's notes are the notes of the candidate it promotes.

## Verified release artifacts (engineering:release-artifacts)

The release workflow builds versioned prebuilt archives from a recorded source revision and publishes them with
checksums and a build attestation for every asset after the required checks pass. Artifact targets follow
`decision:release-automation/release-targets` and `decision:release-automation/release-build-baseline`, with automation
following `decision:release-automation/release-automation`. Release policy follows `decision:shared-release-governance`
and `decision:release-policy-baseline`. Serves `product:publish-platform-release`.

Acceptance:

- A documented version/tag operation triggers or prepares the release; the tag, package metadata, executable version,
  and artifact identifiers agree, and an inconsistent version fails the release checks.
- A candidate tag `vX.Y.Z-rc.N` publishes a prerelease; the stable `vX.Y.Z` builds from a commit whose only change from
  the latest candidate's is the version, and the release checks fail on any other difference.
- Linux executables are statically linked; the smoke test runs each in a minimal and an old-stable distribution
  container, and a dynamic libc dependency fails the check.
- macOS executables build with the deployment target set to the release minimum; the smoke test runs `codesign -v` on
  each and fails on a missing signature.
- Published artifacts have checksums and GitHub build-provenance attestations, contain the platform executable, the
  FSL-1.1-ALv2 license, and the third-party notices under `decision:release-automation/distribution-license`, and
  exclude development caches, credentials, and test-only executables.
- A release smoke check extracts the archive and runs help and version on each supported execution target; compilation
  alone is not treated as proof that a packaged binary runs.
- Packaging explicitly disables the foundation's development-sample feature and excludes the sample executable; archive
  and Homebrew checks prove that runtime settings and PATH entries cannot enable sample dispatch.
- The release workflow records the source revision and check results and does not silently replace an already published
  version with different artifacts.
- Ordinary build/test checks do not need publishing credentials; publishing permissions are scoped to the release path.

## Homebrew formula (engineering:homebrew-distribution)

Each release generates a Homebrew formula that installs the matching verified prebuilt artifact for each supported
Homebrew target, with its checksum, version, and license recorded in the formula. The formula is verified in a throwaway
tap under `decision:release-automation/first-release-acceptance`; publishing it to `c5xlabs/tap` is
`epic:homebrew-tap`'s, under `decision:homebrew-channel`. Serves `product:homebrew-installation`.

Acceptance:

- The generated formula references only assets the same release has published, with their published checksums.
- Formula checks and installation smoke tests verify help, version, upgrade, and uninstall in a throwaway tap and a
  controlled Homebrew environment, not the developer's live installation; the upgrade test starts from a controlled
  prior-version fixture.
- Formula installation downloads prebuilt artifacts and requires no Rust compiler, Python runtime, or Winter product
  dependency.
- The code repository documents release prerequisites and the supported target matrix so publishing is repeatable rather
  than a collection of machine-local steps.
