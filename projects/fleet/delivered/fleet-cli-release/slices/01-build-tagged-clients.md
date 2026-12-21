---
name: build-tagged-clients
external: github:paul-gross/blizzard#2873
depends-on:
  - epic:fleet-cli-parity
  - epic:platform/release-automation
---

# Build both clients with the Fleet version

Implement `build` in [Fleet packaging commands](../spec.md#fleet-packaging-commands) and the
[tagged build](../spec.md#tagged-build) for `engineering:tagged-clients` and `product:published-clients` under
`decision:fleet-cli-release/promotion`.

## Change

- Add the Fleet release driver, version validation and disposable Cargo workspace. Keep the tagged code generation
  inputs, including the Runner prompt, and stamp the inherited package version, preserving locked external dependencies.
- Correct the pending source-client note before an intervening cut per [release notes](../spec.md#release-notes) and
  `engineering:client-notes`.
- Pin the build tools and license policy, generate notices and prepare final native executables for packaging. Keep the
  development cache helper and source version untouched.

## Acceptance

- `blizzard:unit-test-scoped`: guard fixtures reject malformed versions, mismatched metadata, external lock drift,
  unresolved licenses and failed tools. Candidate and stable builds from one fixture leave its source tree identical.
- `fleet-cli:full`: the independent Runner build with its embedded prompt and existing development handoff pass.
- `blizzard:change-notes` and `blizzard:manual-change-notes`: a throwaway cut renders only source-client availability,
  with no claim of published downloads.
