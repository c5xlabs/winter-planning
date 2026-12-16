---
name: first-launch
external: github:c5xlabs/winter#98
depends-on:
  - use-command
code:
  - winter/crates/cli/src/main.rs::modern
  - winter/crates/cli/src/main.rs::Announcing
  - winter/crates/platform/src/cli.rs::dispatch_failure_reply
  - winter/crates/test-harness/tests/service/dispatch.rs::explicit_groups_never_fall_back_to_python
---

# Enable automatic acquisition and first selection on ordinary dispatch

Switch the modern CLI route under `decision:component-version-management/first-run-selection` for
`product:first-run-install`, `product:offline-components`, `engineering:release-access` and
`engineering:default-publication`. Automatic cache and default writes break the cache-only invocation contract under
`engineering:release-versions` and [Compatibility and rollout](../spec.md#compatibility-and-rollout).

## Change

- Apply [Exact installation and launch](../spec.md#exact-installation-and-launch) for Workspace, hub and runner. Acquire
  only the selected version when one exists. Only online absence of selection enters `First` in
  [Default changes](../spec.md#default-changes). Use the bound defaults writer and the winner's held entry.
- Replace the unconditional miss refusal with access-specific recovery. Offline unselected dispatch names `winter use`;
  an offline selected miss names the exact install. Keep the cached-only library entry point.
- Flush save and durability notices before replacement. Record the modern write boundary, update affected regressions
  and add the breaking upgrade note explaining both permanent offline controls.

## Acceptance

- A selected cache hit never discovers or installs. A masked invalid default does not block a pin. A reached
  configuration error, failed fetch or verification, invalid entry or failed save prevents replacement, fallback and
  implicit selection. A failed save leaves the verified release available: `winter:component-test`.
- The winner alone announces the save on stderr. A fetch warning precedes the save notice or edit error. Notice failure
  exits `1` before replacement; replacement failure exits `126`. Neither rolls back a saved default: `winter:unit-test`.
- Each group verifies a missing exact pin, directory choice or default and passes the original invocation without
  changing selections. Group `--help` reaches the component. Offline misses and unselected calls exit `127` with
  distinct hints, no lookup, guessing, Python or PATH fallback: `winter:service-test`.
- First use and first use after clear choose the highest stable release, save before execution and retain it on
  component failure. A later invocation ignores newer publications, runs offline and leaks no setup descriptors:
  `winter:service-test`.
- With valid and malformed overrides, first discovery and missing selected releases use official paths. A matching
  rehearsal entry outside the configured cache never satisfies a launch. The offline hint explains how to fetch the
  official build despite an exported override: `winter:service-test`.
- The cached-only exercise still runs offline. The breaking note and upgrade instructions satisfy the release gate:
  `winter:manual`, `winter:notes-check`, `winter:notes-owed`.
