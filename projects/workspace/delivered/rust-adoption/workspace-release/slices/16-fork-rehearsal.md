---
name: fork-rehearsal
external: github:paul-gross/winter#857
depends-on:
  - release-guidance
code:
  - winter-workspace/crates/dev/tests/architecture.rs::the_matrix_declares_its_manual_methods_each_with_its_setup_its_success_and_where_it_runs
---

# Rehearse a real candidate on a public fork

Add and run the [fork exercise](../spec.md#fork-rehearsal) for `product:rehearse-workspace-release`,
`engineering:fork-publication` and `engineering:compatibility-evidence`. Before transfer, a maintainer pushes the
candidate tag on the fork under `wctx:release-tag-approval`.

## Change

- Register `workspace:manual-release-rehearsal` in the [matrix and driver assertions](../spec.md#verification-inputs).
  On a public fork with Actions enabled, prepare the fork-only metadata and regenerated workflow, cut the candidate and
  run the full gate. Require the [pre-tag checks](../spec.md#candidate-and-promotion) on that exact fork commit.
- Follow the published instructions from a disposable project. Retain the fork release URL and native results in the run
  summary. Keep fork tags, metadata and promotion evidence out of the official repository.

## Acceptance

- `workspace:manual-release-rehearsal` matches the fork tag's peeled commit to the fork's successful distribution plan
  and generated workflow checks.
- `workspace:manual-release-rehearsal` observes a prerelease on the fork alone. All native smoke checks and real
  Homebrew install, upgrade, run and uninstall checks passed before announce. Public downloads, formula links and
  attestations resolve to that fork, tag and run.
- `workspace:manual-release-rehearsal` confirms the page names the fork and exact version. Each target records the
  verified archive digest, launcher and matching direct and routed results, including context and provider checks.
- `workspace:manual-release-rehearsal` verifies the ordinary cache and selections are untouched. Removing the isolated
  entry in the disposable fixture makes the documented run fail without fetching an official build.
