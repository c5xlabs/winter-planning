---
name: verify-tagged-inventory
external: github:paul-gross/blizzard#2878
depends-on:
  - package-role-archives
code:
  - blizzard/scripts/verify-release.sh::attest_verify
  - blizzard/tests/guards/test_verify_release.py::_Release
---

# Verify the release inventory selected by the tagged tree

Extend [published verification](../spec.md#published-verification) for `engineering:combined-inventory` and
`product:published-clients`. Read the [inventory discriminator](../spec.md#data) under
`decision:fleet-cli-release/inventory-cutover` before any release carries it.

## Change

- Teach the standalone verifier to resolve the immutable source and require the appropriate exact inventory. Keep
  compatibility-report ancestry and the wheel, image and installation checks independent.
- Separate repository lookup from the tagged publisher identity, including the original image names, signed identities
  and requirements URLs. `initiative:winter-rebrand` owns the new schema and live migration.
- Validate checksum coverage, individual sidecars and client provenance against the exact tag and commit. Keep the
  script runnable alone; extend the existing offline GitHub and signing fixtures.

## Acceptance

- `blizzard:unit-test-scoped`: an older tree and a maintenance tag without the marker pass with the original set. Marked
  candidate and stable fixtures require every client pair. Omitting all clients cannot trigger legacy mode.
- `blizzard:unit-test-scoped`: failed lookups, truncated trees, wrong marker type, unexpected assets, incomplete sums,
  bad sidecars and valid attestations for the wrong tag, workflow or commit fail the isolated script.
- `blizzard:unit-test-scoped`: simulate transferred lookup of both Blizzard shapes. Require the original publishing
  identity and embedded URLs, reject unknown schemas and never retry verification with a different signer.
