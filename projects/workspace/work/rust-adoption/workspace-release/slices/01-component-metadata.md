---
name: component-metadata
external: github:paul-gross/winter#842
depends-on:
  - epic:platform/release-automation
code:
  - winter-workspace/crates/dev/src/architecture.rs::unpublished
  - winter-workspace/crates/cli/tests/root.rs::version_prints_the_program_and_its_version_on_stdout
---

# Identify the distributable Workspace component

Bind the [Workspace build](../spec.md#workspace-build) to the [component declaration](../spec.md#data) for
`product:complete-workspace-install` and `engineering:artifact-completeness`. Keep the full package version under
`engineering:release-versions` and the static manifest under `decision:platform/component-install/component-manifest`.

## Change

- Share version, repository and private publication settings across the four packages. Check all four in the driver's
  package rules. Opt only the CLI into distribution and add the distribution profile.
- Supply the handoff and executable in the root manifest. Leave installed identity fields to the launcher.
- Describe the package checks in the matrix's existing driver method under
  [Verification inputs](../spec.md#verification-inputs).
- Derive the executable test's expected version from Cargo. Keep the binary's existing version source and scripted
  library identities.

## Acceptance

- `workspace:architecture` checks the package set, repository inheritance, distribution eligibility and static
  declaration. A publishable member, extra executable or installed-only manifest field fails.
- `workspace:executable-test` observes `winter-workspace` and the complete package version on stdout, including the
  candidate suffix in a candidate build.
