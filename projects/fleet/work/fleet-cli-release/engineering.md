# Fleet CLI release engineering requirements

For `epic:fleet-cli-release`.

## Tagged builds (engineering:tagged-clients)

Build both clients from the tagged revision under `decision:fleet-cli-release/promotion`. Block publication unless both
Cargo package versions and both packaged executables' `--version` outputs match the validated tag version without its
leading `v`, including any `-rc.N` suffix. Serves `product:published-clients`.

## Release evidence (engineering:promotion-proof)

On client-bearing lines, require a successful published candidate from the same commit for every stable tag under
`decision:fleet-cli-release/patch-candidates`. A skipped target or a rerun cannot supply missing release evidence.
Serves `product:published-clients`.

## Client changes in Fleet notes (engineering:client-notes)

Include user-visible client changes in Blizzard's existing note checks, cut and rendering, including upgrade guidance
for breaking changes. Publish the full notes of the candidate selected by `engineering:promotion-proof` on promotion.
Serves `product:published-clients`.

## Component archives (engineering:client-archives)

Package `winter-hub` and `winter-runner` separately under `engineering:platform/release-automation/release-asset-layout`
and `decision:platform/component-install/component-manifest`. Serves `product:install-either-client`.

Acceptance:

- Each of the eight archives has its own `.sha256` asset. Each static `component.toml` declares `handoff = 1` and the
  executable for that role.
- Before publication, extract and run both packaged clients on each native target under
  `engineering:cli-runtime-baseline`. Check help and version, static musl linkage on Linux, and the deployment minimum
  and signature on macOS.
- Exercise each role's formula in a throwaway tap with the staged assets. Publication to the tap and integration with
  the component cache remain subject to `decision:platform/homebrew-components`.

## Complete release inventory (engineering:combined-inventory)

Under `decision:fleet-cli-release/publication`, a missing or failed client build, archive check, formula check or native
smoke test blocks both the image push and GitHub publication. Serves `product:published-clients`.

Acceptance:

- `SHA256SUMS` and build provenance checks cover all eight archives and all eight checksum files alongside the existing
  assets.
- Post-publication verification checks the exact asset set, downloads, checksums and attestations for the tagged build.
  Verification of releases predating the clients still accepts their original inventory.
- A candidate that fails verification cannot be promoted. Published assets are never replaced.

## Clean installation (engineering:client-installation)

Verify each published role on every supported target with a compatible released launcher, an empty isolated cache and
only that role selected at the tagged version. Serves `product:install-either-client`.

Acceptance:

- Before the move, use `WINTER_HUB_RELEASE_REPO` or `WINTER_RUNNER_RELEASE_REPO` on the exact install only and launch
  from the reported rehearsal cache. Prove the official path against local fixtures;
  `epic:winter-rebrand/repository-migration` owns the first live run from the new repository.
- The installed executable matches the verified archive. Help and version work directly and through `winter <role>`,
  with the other role absent and the selection unchanged.

## Tag-path launcher (engineering:parity-launcher)

Tag-triggered parity checks use the same pinned launcher distribution as installation checks, under
`engineering:platform/release-automation/release-integration`. They must run without fetching Winter source, including
when a test lazily prepares its own clients. Serves `product:published-clients`.
