---
name: updater-signer
code:
  - blizzard-infra/deploy/bin/blizzard-update::verify_signature
---

# Bind the updater to the new image signer

Bind new pins to their signer in the [release flow](../spec.md#flows) for `engineering:artifact-provenance` under
`decision:winter-rebrand/hub-image`.

## Change

- The updater accepts `ghcr.io/c5xlabs/winter-fleet-hub` only when signed by the `c5xlabs/winter-fleet` release workflow
  and tag, or the corresponding commit for a development build.
- A prior pin keeps its original verified signer for recovery. The running pin stays in force; no pin moves here.

## Acceptance

- `blizzard-infra:updater-smoke` selects each image's signer and fences a matching tag from another owner or a failed
  check; its stub cannot establish authenticity.
- `blizzard-infra:static-contract` accepts the new image repository and still rejects moving references.
