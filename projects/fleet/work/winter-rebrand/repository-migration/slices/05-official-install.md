---
name: official-install
depends-on:
  - transfer-bindings
  - updater-signer
  - epic:platform/component-install
---

# Verify the first official Winter Fleet release

Complete the public [release flow](../spec.md#flows) for `product:release-origin` and `engineering:artifact-provenance`
under `decision:platform/component-install/release-source`.

## Change

- Before the first new tag, switch the hub image to `ghcr.io/c5xlabs/winter-fleet-hub` under
  `decision:winter-rebrand/hub-image` in the release and push workflows, `scripts/release-inventory.sh`, the Compose
  image default in `packaging/docker/compose.yaml` and `.env.example`, and the install, upgrade, verifying and CI
  guides. Examples naming a release from before the transfer keep its original image.
- Publish a maintainer-tagged candidate from the verified repository under `decision:release-policy-baseline`. Verify
  each official role from an empty cache without fork overrides. Compare the published set to a rehearsal of the tagged
  source; refresh the rehearsal if transfer edits changed it.
- Prepare each deployment pin as a reviewed, unmerged change to the deployment repository's `deploy/release.env`; the
  cutover window merges and deploys it. Record the previous recovery build and resolve any `BLIZZARD_HUB_IMAGE` hold
  before accepting the pin.

## Acceptance

- `blizzard:release-set` verifies independent installs without Workspace, a checkout or the other role on all four
  targets. Check selected help and version. Match tag, source, asset attestations, target, checksum, wheel dependencies
  and signed image digest. A missing or mismatched attestation blocks the pin.
- `blizzard:release-set` requires a `v{X.Y.Z}-rc.{N}` tag's wheel and image to report `{X.Y.Z}rc{N}`; a candidate number
  lost or changed in normalization fails.
- `blizzard:docs-references`, extended to image references, finds `ghcr.io/c5xlabs/winter-fleet-hub` as the released
  Compose default and in current guidance, with `ghcr.io/paul-gross/blizzard-hub` only in examples naming a release from
  before the transfer.
- `blizzard:release-set` checks unmarked and schema 1 Blizzard tags from the moved repository, plus schema 2 for each
  applicable publisher. Substituting the current signer on an old tag fails.
- `blizzard-infra:static-contract` rejects incomplete or moving deployment references. A failed check leaves the current
  deployment pinned.
