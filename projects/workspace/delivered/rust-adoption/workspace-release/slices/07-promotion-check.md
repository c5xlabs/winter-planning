---
name: promotion-check
external: github:paul-gross/winter#848
depends-on:
  - tag-checks
---

# Prove stable source against the latest official candidate

Extend both tag checks with [Candidate and promotion](../spec.md#candidate-and-promotion) for
`product:publish-workspace` and `engineering:fork-publication`. Under `wctx:release-candidate-first`, only verified
official source can be promoted.

## Change

- Find the highest numeric candidate for the stable version in the official repository. Require its published prerelease
  and successful `release.yml` verification for that tag and peeled commit.
- Compare the candidate and stable trees. Permit only the workspace version and corresponding member version changes in
  the lockfile. A missing result or failed candidate requires a new candidate.

## Acceptance

- `workspace:architecture` exercises tagged scratch histories and fake run records. A version-only promotion of the
  highest verified candidate passes. An older success cannot cover a newer failure.
- `workspace:architecture` rejects missing, failed or mismatched evidence, including a fork success for the same tag and
  commit. A changed dependency, note, file mode or unrelated source edit also blocks promotion.
