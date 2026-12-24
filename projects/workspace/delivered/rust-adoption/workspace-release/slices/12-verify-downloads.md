---
name: verify-downloads
external: github:paul-gross/winter#853
depends-on:
  - tag-checks
---

# Verify published assets against the announcing run

Implement the public download checks in [Distribution](../spec.md#distribution) for `product:publish-workspace`,
`product:rehearse-workspace-release` and `engineering:fork-publication`. Bind each [asset](../spec.md#data) to its
source under `wctx:release-attestations`.

## Change

- Compare the [complete GitHub upload inventory](../spec.md#verification-inputs) for the announcing repository and tag
  with the expected set. Check the distribution manifest's list independently. Download every uploaded asset from its
  public URL and compare the archives with both checksum sources and the formula's URLs and digests.
- Check every attestation against the repository, tagged commit and announcing workflow run. Pass verified archive
  digests by target to the [install boundary](../spec.md#verification-inputs) only after all checks pass.
- Report the offending release and asset. Never repair a failed release by overwriting it.

## Acceptance

- `workspace:architecture` runs the verifier against fake downloads and attestations. Complete official and fork sets
  yield the expected per-target digests. A missing asset, failed download, bad digest or upstream formula URL on a fork
  fails verification.
- `workspace:architecture` rejects an extra upload absent from an otherwise correct manifest, an incomplete inventory
  lookup and a manifest omitting an expected upload. The manifest itself requires a verified attestation.
- `workspace:architecture` rejects absent provenance or a different repository, commit or run even with identical bytes.
  Failure supplies no install result and makes no release write.
