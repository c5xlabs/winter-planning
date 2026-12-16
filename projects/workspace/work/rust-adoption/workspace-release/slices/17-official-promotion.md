---
name: official-promotion
external: github:paul-gross/winter#858
depends-on:
  - fork-rehearsal
code:
  - winter-workspace/crates/dev/tests/architecture.rs::the_matrix_declares_its_manual_methods_each_with_its_setup_its_success_and_where_it_runs
---

# Verify official publication and promotion after transfer

Exercise [Candidate and promotion](../spec.md#candidate-and-promotion) in the transferred non-fork repository for
`product:publish-workspace`, `product:complete-workspace-install`, `engineering:release-consumer` and
`engineering:compatibility-evidence`. The maintainer controls both tags under `wctx:release-tag-approval`.

## Change

- Register `workspace:manual-release-promotion` in the [matrix and driver assertions](../spec.md#verification-inputs).
  Use official metadata and a fresh official candidate after transfer. Verify its own run before preparing the stable
  version-only change.
- Run the full gate and require the pre-tag checks separately for the candidate and stable commits. Compare both release
  pages, provenance and [clean installs](../spec.md#clean-install) using the launcher's default source. Record evidence
  with each run.

## Acceptance

- `workspace:manual-release-promotion` matches each tag's peeled commit to successful distribution plan and generated
  workflow checks in the official repository before that tag was pushed.
- `workspace:manual-release-promotion` observes the official prerelease followed by a stable release based on the
  highest verified official candidate. Promotion accepts only the version changes.
- `workspace:manual-release-promotion` compares each page's release notes with the candidate's stable-version changelog
  section. Both must identify every breaking change and include its upgrade steps.
- `workspace:manual-release-promotion` verifies the published assets and attestations for each tag. On all four targets
  the ordinary cache receives the exact selected build, both entry points report it and bundled context and provider
  declarations work without changing selections.

## Out of scope

- Repository transfer is a prerequisite for this exercise. The milestone's one-time parity review is independent of
  release approval under `decision:parity-review`.
