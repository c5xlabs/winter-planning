---
name: release-governance
external: github:c5xlabs/winter#47
---

# Write the release governance into winter-context

Add the release governance leaf to `c5xlabs/winter-context`: the policy baseline of `decision:release-policy-baseline`,
the versioning rules of `engineering:release-versions`, the layout of `engineering:release-asset-layout`, the runtime
baseline of `engineering:cli-runtime-baseline`, and the checks every product release runs. Delivers the governance part
of `engineering:release-integration` under `decision:shared-release-governance` and
`decision:release-automation/per-repo-release-tooling`.

## Change

- A `winter-context` leaf states the adopted rules (candidate then stable with only the version changed, change notes
  with upgrade notes first, build attestations on every asset, the maintainer's tag as approval, compatibility judged
  against released versions) and the deferred ones (train, release branches and patch lines, flags, compatibility-floor
  checks).
- The leaf states the versioning rules: new products start at `0.1.0`, the pre-1.0 and post-1.0 compatibility rules,
  deprecation before removal, the `vX.Y.Z` and `vX.Y.Z-rc.N` tag forms, and the tag agreeing with the package version.
- The leaf states the asset layout, including the archive's internal directory and a component archive's static
  `component.toml` declaring `handoff` and `executable`, and that a layout change is breaking for `winter install`.
- The leaf states the runtime baseline: the four targets, static musl on Linux, the macOS minimum and how it is set,
  ad-hoc signing on both macOS architectures, smoke execution on native runners, and that product-specific tools and
  provider prerequisites are declared separately rather than changing the baseline.
- The leaf lists the required checks: tag and version agreement, promotion, no replacement, layout and checksum,
  packaged smoke on every target, sample exclusion where a product has one, formula in a throwaway tap, and
  post-announce verification.
- The leaf is routed from `winter-context`'s index with its own rule ids.

## Acceptance

- `winter lint` and the repository's own checks pass on `winter-context`.
- Each rule in the leaf has a citable id, and the leaf restates no product's tooling or commands.
