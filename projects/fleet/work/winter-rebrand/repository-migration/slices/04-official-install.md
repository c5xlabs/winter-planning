---
name: official-install
depends-on:
  - transfer-bindings
  - epic:platform/component-install
---

# Verify the first official Winter Fleet release

Complete the public [release flow](../spec.md#flows) for `product:release-origin` and `engineering:artifact-provenance`
under `decision:platform/component-install/release-source`.

## Change

- Publish a maintainer-tagged candidate from the verified repository under `decision:release-policy-baseline`. Extend
  `fleet:transfer-rehearsal` to verify each official role from an empty cache without fork overrides. Compare the
  published set to a rehearsal of the tagged source; refresh the rehearsal if transfer edits changed it.
- Prepare installation guidance and deployment references. Record the previous recovery build and any image hold.

## Acceptance

- `blizzard:release-set` and `fleet:transfer-rehearsal` verify independent installs without Workspace, a checkout or the
  other role on all four targets. Check selected help and version. Match tag, source, asset attestations, target,
  checksum, wheel dependencies and signed image digest. A missing or mismatched attestation blocks the pin.
- `blizzard:release-set` checks unmarked and schema 1 Blizzard tags from the moved repository, plus schema 2 for each
  applicable publisher. Substituting the current signer on an old tag fails.
- `blizzard-infra:static-contract` rejects incomplete or moving deployment references. A failed check leaves the current
  deployment pinned.
