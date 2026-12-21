---
name: prove-clean-install
external: github:paul-gross/blizzard#2879
depends-on:
  - package-role-archives
  - epic:platform/component-install
---

# Prove installation through a pinned Winter launcher

Implement `preflight` and `install` from [clean install](../spec.md#clean-install) and the [pin schema](../spec.md#data)
for `engineering:client-installation` and `product:install-either-client` under
`decision:platform/component-install/workspace-rehearsal`.

## Change

- Register and document `fleet-cli:launcher-pins` in `blizzard-context` and implement its read-only check of the
  [published launcher evidence](../spec.md#data).
- Require a maintainer-published Platform release supporting both exact overrides before landing. Verify provenance and
  the four native hashes, then record the [staged pins](../spec.md#data). Leave the root discriminator absent.
- Fetch and verify the launcher, serve staged pairs over loopback for both repository modes and reuse the clean install
  routine for live downloads with fixture inputs removed.
- Check each isolated selection, manifest, executable and invocation against the staged role. Clean up on failure.

## Acceptance

- `fleet-cli:launcher-pins`: record the successful Platform release run, peeled tag commit and four matching archive
  hashes. Each downloaded archive and checksum source verifies against that run.
- `blizzard:unit-test-scoped`: a wrong release run, mismatched source commit, failed attestation or missing target stops
  pin verification before any downloaded executable runs.
- `blizzard:unit-test-scoped`: reject missing or altered pins before execution, leaked overrides, wrong cache, changed
  selection, incorrect manifest, wrong binary and absent or failing role commands.
- `blizzard:unit-test-scoped`: fixture processes observe the exact role and version, rehearsal-only source and reported
  home, official mode without overrides, empty executable search path and cleanup after failure.
