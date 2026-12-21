---
name: smoke-native-packages
external: github:paul-gross/blizzard#2875
depends-on:
  - package-role-archives
---

# Exercise the extracted executables on their native systems

Implement `smoke` from [tagged build](../spec.md#tagged-build) and [release identity](../spec.md#release-identity) under
`engineering:cli-runtime-baseline` for `engineering:client-archives`, `engineering:tagged-clients` and
`product:published-clients`.

## Change

- Extract each checked archive outside the checkout and inspect platform, architecture and linkage or signature and
  deployment minimum. Run the extracted files with clean homes.
- Pin the Linux smoke images and repeat the help and version probes in both network-disabled containers.

## Acceptance

- `blizzard:unit-test-scoped`: tool doubles exercise the native inspection branches and reject wrong architecture,
  dynamic Linux binaries, bad macOS minimum or signature, and a failed container probe.
- `blizzard:unit-test-scoped`: fixture executables show the probe runs the extracted role and refuses a nonzero result,
  wrong help identity or a candidate reporting the stable version.
