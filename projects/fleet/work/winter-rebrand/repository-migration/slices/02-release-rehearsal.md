---
name: release-rehearsal
depends-on:
  - epic:winter-rebrand/product-identity
  - epic:winter-rebrand/service-runtime
  - epic:fleet-cli-release
code:
  - blizzard-infra/deploy/bin/blizzard-update::verify_signature
---

# Rehearse publication and recovery from immutable artifacts

Prepare the [release flow](../spec.md#flows) for `product:release-origin` and `engineering:artifact-provenance` under
`decision:platform/component-install/release-source` and `decision:winter-rebrand/python-names`.

## Change

- Stage client archives, checksums, wheel, dependency hashes and image for the same source revision. Check the release
  workflow and registry references without requiring an existing public tag at the destination.
- Bind the new signing identity to new pins and preserve verified prior artifacts and their original identity for
  recovery. Keep the running pin in force.
- Check the public Blizzard cut and all eight published install records. Extend the inventory and verifier for the new
  origin while retaining the original publisher for historical tags. Add `blizzard:release-set` for staged and published
  verification, including a real pull and signature check of the retained rollback digest before transfer.

## Acceptance

- `blizzard:release-set` accepts prior and combined candidate inventories and rejects missing, duplicate, unexpected or
  mixed-version assets. Verify the prior digest against the original signer without stubs or redirect assistance.
- `blizzard:release-set` rejects pre-floor tags before lookup, unknown schemas and missing public install evidence.
- `blizzard-infra:updater-smoke` checks signer selection and rejection paths with its stub; it cannot establish
  authenticity.
