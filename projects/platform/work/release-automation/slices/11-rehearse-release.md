---
name: rehearse-release
external: github:c5xlabs/winter#46
depends-on:
  - release-smoke-job
  - release-formula-job
  - release-verify-job
  - release-body-job
---

# Rehearse the release workflow end to end on a fork

Run the complete workflow on a public fork of `c5xlabs/winter` with rehearsal versions, so the live behaviour of the
[release workflow](../spec.md#flows) is proven before a real tag exists. Adds the rehearsal as a manual exercise. Proves
`engineering:release-artifacts`, `engineering:release-asset-layout`, `engineering:homebrew-distribution`, and
`engineering:cli-runtime-baseline` on real runners.

## Change

- `context/verification/exercises.md` gains `winter:manual-release-rehearsal`: on the fork, a branch sets
  `[workspace.package] repository` to the fork and a rehearsal version, regenerates `release.yml`, is cut and tagged as
  a candidate, then promoted, following the flows; then the failure tags below are pushed.
- `context/verification/matrix.md` lists the exercise.
- This slice fixes any defect the rehearsal finds in `c5xlabs/winter`, with the script tests that would have caught it,
  before the exercise is recorded as passing; the rehearsal branch's `repository` change never merges.

## Acceptance

- The candidate run shows `release-check`, the four `release-smoke` jobs, and the four `release-formula` jobs run and
  pass, not skipped, before announce creates a prerelease; `release-verify` and `release-body` pass after it.
- The promoted run passes the promotion check and every job, and announce creates a release.
- A tag whose version disagrees with `Cargo.toml` builds nothing, and announce does not run.
- A branch that packages the `dev-sample` feature fails `release-smoke`, and announce does not run.
- On every run that announces, the Linux executables have no `NEEDED` entry, the macOS executables report minimum OS
  15.0 and pass `codesign -v` on both architectures, every asset verifies with `gh attestation verify`, the formula's
  urls point at the fork's release, the release notes equal the `## X.Y.Z` section of `CHANGELOG.md`, and the release
  body has no Homebrew install section.
