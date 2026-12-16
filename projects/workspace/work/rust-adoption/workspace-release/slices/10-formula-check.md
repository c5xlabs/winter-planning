---
name: formula-check
external: github:paul-gross/winter#851
depends-on:
  - native-packages
---

# Exercise the standalone formula in a throwaway tap

Build the [formula job](../spec.md#distribution) for `product:publish-workspace`, `product:rehearse-workspace-release`
and `engineering:fork-publication`. `decision:platform/homebrew-components` leaves live tap and launcher integration
open. The standalone check under `wctx:release-required-checks` can proceed independently.

## Change

- Validate every generated formula URL and checksum against this repository's staged release before substituting local
  files. Keep the original checksums.
- Add the CI-only `release-formula` workflow and upgrade fixture on the native matrix. Install the fixture, upgrade to
  the staged package, run help and version, then uninstall and remove the temporary tap.
- Keep the version cache separate from the Homebrew installation. Use no production tap credentials.

## Acceptance

- `workspace:architecture` runs the script with stand-ins. It refuses a developer installation, wrong tag, wrong digest
  or upstream URL on a fork before a local rewrite can hide the error.
- `workspace:architecture` exercises install, upgrade, help, version and uninstall with a recording stand-in. A wrong
  version, a missing cache marker or a failed step fails the job and identifies the step.

## Out of scope

- `fork-rehearsal` exercises the real Homebrew lifecycle on native CI runners.
