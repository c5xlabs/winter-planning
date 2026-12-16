---
name: release-workflow
external: github:paul-gross/winter#855
depends-on:
  - promotion-check
  - package-smoke
  - formula-check
  - release-body
  - verify-downloads
  - install-probe
  - epic:platform/component-install
code:
  - winter-workspace/crates/dev/src/architecture.rs::workflow
---

# Generate the tag workflow with all checks attached

Connect the [release jobs](../spec.md#distribution) and [clean install](../spec.md#clean-install) for
`product:publish-workspace`, `product:rehearse-workspace-release`, `engineering:release-consumer` and
`engineering:compatibility-evidence`. Landing requires a published fork-capable `winter` archive and SHA-256 for every
target, beyond completion of the installer code. Under `wctx:release-tag-approval` only a maintainer's tag starts
publication.

## Change

- Pin a [released launcher](../spec.md#system) supporting exact fork installs, with a digest per target. In
  `release-verify`, run the probe on each native runner after public verification. Verify both the launcher pin and the
  target's reference archive digest before use. Record the results in the run summary.
- Bind all local reusable workflows and generate `release.yml` in the same change. Require plan and publish checks for
  candidates and stable releases. Attest every asset before announce creates the release.
- Run body editing and verification after announce. Both must succeed. Apply the
  [failure rules](../spec.md#candidate-and-promotion) and job permissions to the event repository throughout.
- Check the generated workflow for drift and the distribution plan for the proposed tag in branch and pull-request CI.
  Require both [pre-tag checks](../spec.md#candidate-and-promotion) to pass in the publishing repository on the exact
  prepared commit, including fork-only changes. Keep the Rust gate independent of release tools and credentials.

## Acceptance

- The generated workflow check added here rejects drift. With prerelease publishing disabled and the workflow
  regenerated, the distribution plan check still fails. Neither revision qualifies for a tag.
- `workspace:architecture` verifies the tag-only trigger, job inputs and permissions. Failed pre-publication checks,
  including skipped builds after plan failure, cannot reach announce. The candidate path runs all publish checks.
- `workspace:architecture` exercises the verification handoff. A failed download check skips installation. A bad
  launcher pin or changed archive stops the affected target before execution.
- `workspace:architecture` checks candidate versus stable release flags and both post-announce jobs. A failed target
  leaves the published release intact and prevents a successful promotion record.
- `workspace:full-gate` passes without a release token or a live release.
