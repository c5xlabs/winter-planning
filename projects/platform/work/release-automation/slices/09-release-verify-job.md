---
name: release-verify-job
external: github:c5xlabs/winter#44
depends-on:
  - release-workflow
code:
  - winter/crates/test-harness/src/bin/winter-dev/checks.rs::SCRIPTS
---

# Verify the published release from outside

Add `scripts/release-verify.sh` and the `release-verify` post-announce job, which re-downloads every published asset,
checks its checksum and build attestation, and checks that the published formula points only at published assets.
Delivers the attestation, source-revision, and published-result parts of `engineering:release-artifacts`,
`product:publish-platform-release`, and `product:shared-release-path`, and the published-asset rule of
`engineering:homebrew-distribution`, with [`release-verify.sh`](../spec.md#scriptsrelease-verifysh).

## Change

- `release-verify.yml` runs `release-verify.sh <tag>` after announce with `contents: read`, using only public URLs and
  `gh attestation verify` against the repository running the workflow.
- `dist-workspace.toml` adds `./release-verify` to `post-announce-jobs`, and `release.yml` is regenerated; the workflow
  declares the `plan` input.
- `cargo dev check` runs `bash -n` on `release-verify.sh`, and `context/tooling/development.md` lists it.

## Acceptance

- Script tests against a stubbed release fail each check with its named line: a missing asset, a checksum that disagrees
  with its `.sha256` or its `sha256.sum` line, an attestation that does not verify, an attestation naming another
  commit, and a formula url outside the release's assets.
- The same tests pass a stubbed release whose assets, checksums, attestations, and formula agree.
- The generated `release-verify` job holds `contents: read`, and `release-verify.yml` references no `secrets.*`.
