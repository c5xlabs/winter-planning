---
name: release-rehearsal
depends-on:
  - epic:winter-rebrand/product-identity
  - epic:winter-rebrand/python-package
  - epic:winter-rebrand/service-runtime
  - epic:fleet-cli-release
---

# Rehearse publication and recovery from immutable artifacts

Prepare the [release flow](../spec.md#flows) for `product:release-origin` and `engineering:artifact-provenance` under
`decision:platform/component-install/release-source`, `decision:winter-rebrand/python-names` and
`decision:winter-rebrand/hub-image`.

## Change

- Stage client archives, checksums, wheel, dependency hashes and image for the same source revision. Check the release
  workflow and registry references without requiring an existing public tag at the destination.
- Check the public Blizzard cut and all eight published install records. Extend the inventory and verifier for the new
  origin while retaining the original publisher for historical tags, deriving each tag's image from its recorded
  publisher. Add `blizzard:release-set` for staged and published verification, including a real pull and signature check
  of the retained rollback digest before transfer.

## Acceptance

- `blizzard:release-set` accepts prior and combined candidate inventories and rejects missing, duplicate, unexpected or
  mixed-version assets. Verify the prior digest against the original signer without stubs or redirect assistance.
- `blizzard:release-set` rejects pre-floor tags before lookup, unknown schemas and missing public install evidence.
- `blizzard:release-set` checks each tag's image under its recorded publisher, `ghcr.io/paul-gross/blizzard-hub` for
  Blizzard tags, and fails a tag whose image names another publisher; `scripts/verify-release.sh` holds no fixed image
  repository.

## Out of scope

- The updater's signer binding for new pins is updater-signer.
