---
name: checked-execution
external: github:c5xlabs/winter#89
depends-on:
  - deprecate-linked-entries
  - version-fixtures
  - cache-view
code:
  - winter/crates/cli/src/main.rs::Host
  - winter/crates/cli/src/main.rs::modern
  - winter/crates/cli/src/main.rs::Announcing
  - winter/crates/platform/src/dispatch.rs::prepare
  - winter/crates/platform/src/cli.rs::dispatch_failure_reply
---

# Switch installation and cached execution to the shared entry check

Apply [Cache](../spec.md#cache) and the guarded handoff in
[Exact installation and launch](../spec.md#exact-installation-and-launch) for `engineering:checked-handoff` and
`product:first-run-install`. Rejecting linked or unusable entries is a break under `engineering:release-versions` and
[Compatibility and rollout](../spec.md#compatibility-and-rollout).

## Change

- Land only after the linked-entry deprecation has shipped in an earlier stable release. Replace the installer's
  linked-entry success regression with a refusal. Use the descriptor-relative check at both installer judgments and
  before staged publication. Reject linked lock paths. Preserve the installer's compatibility errors and never replace
  an invalid entry.
- Bind the host cache read port. For cached modern execution, build `Prepared` from a held entry and the selected
  release. Check identity and `dispatch::prepare`'s path under the guard. Retain it through `Announcing::replace`.
- Keep the cached-only library facade and the CLI's missing and unselected refusals. Update architecture and test
  guidance and add a breaking upgrade note for moving aside and reinstalling invalid entries.

## Acceptance

- An earlier stable tag carries the deprecation, and moving the linked entry aside and reinstalling the exact release
  restores both install and dispatch: `winter:manual-cache-upgrade`.
- An invalid staged executable, including mode `0655`, yields `Unusable` and no publication. A bad existing entry on
  either judgment remains intact, cannot report success and triggers no replacement download: `winter:component-test`.
- Staging sync and rename errors still return `Cache` without publication. Parent sync failure after rename retains
  `Fetched` with a warning and an entry usable offline: `winter:unit-test`.
- Wrong role, version, target, changed executable or lost guard prevents handoff. Preparation reads the guarded
  manifest; replacement failure releases the guard without a second attempt: `winter:component-test`.
- A regular entry succeeds for install and dispatch. A symlink, missing executable or incompatible manifest fails both
  with the cause, without network or fallback. The recorder sees the original invocation, streams, identity and signals
  and no setup descriptors: `winter:service-test`.
- The upgrade note names the stricter check and remedy: `winter:notes-check`, `winter:notes-owed`.
