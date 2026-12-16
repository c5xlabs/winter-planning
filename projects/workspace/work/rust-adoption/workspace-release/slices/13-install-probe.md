---
name: install-probe
external: github:paul-gross/winter#854
depends-on:
  - epic:platform/launcher-shim
---

# Check a clean install before dispatch

Build the [clean install probe](../spec.md#clean-install) for `product:complete-workspace-install`,
`product:rehearse-workspace-release` and `engineering:compatibility-evidence`. Exercise
`decision:platform/component-install/workspace-rehearsal` with a stand-in launcher and
[local fixtures](../spec.md#verification-inputs).

## Change

- Add the probe's stand-ins to the existing driver tests and describe them in the matrix. These tests install no real
  binary. Only `release-workflow` runs the probe with published packages.
- Start outside the checkout with fresh homes, a disposable project selecting the exact version and a clean environment.
  Install into the ordinary cache by default. Only the fork install receives the repository override.
- Require a fresh fetch. For a rehearsal, validate the reported repository and isolated home as data. Check the cached
  manifest and executable against the selected release and verified archive before either launch.
- Check help and version directly and through the selected launcher route without fetching. Read the bundled root
  context and catalog one fixture service per built-in provider without running a backend.
- Check selection bytes, user defaults and cache isolation. Record the release, target, digest, launcher and both launch
  results. Name the first failed step and observed result, then clean up on either exit.

## Acceptance

- `workspace:architecture` exercises both launcher generations and both sources. The stand-in observes only the
  permitted environment, exact install and expected launch paths. No repository override reaches dispatch.
- `workspace:architecture` observes no launch after a failed or cached install, wrong repository or home, invalid
  manifest or substituted executable, including a different build reporting the same version.
- `workspace:architecture` rejects a cache miss, wrong help or version, missing context or provider, a changed
  selection, a new default or a rehearsal write to the ordinary cache. Failures still remove the scratch tree.

## Out of scope

- `release-workflow` supplies the released launcher and verified native archive. Platform owns fetching and dispatch.
