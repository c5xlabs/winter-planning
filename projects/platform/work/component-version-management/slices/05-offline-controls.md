---
name: offline-controls
external: github:c5xlabs/winter#86
depends-on:
  - version-fixtures
code:
  - winter/crates/platform/src/cli.rs::Classification
  - winter/crates/platform/src/cli.rs::classify_with
  - winter/crates/platform/src/cli.rs::dispatch_failure_reply
  - winter/crates/cli/src/main.rs::run
  - winter/crates/test-harness/tests/service/dispatch.rs::explicit_groups_never_fall_back_to_python
---

# Enforce offline access at the launcher boundary

Deliver the controls of `product:offline-components` and `engineering:release-access` on existing routes before
automatic setup, following [Command grammar](../spec.md#command-grammar),
[Replies and exits](../spec.md#replies-and-exits) and [Compatibility and rollout](../spec.md#compatibility-and-rollout).

## Change

- Capture the leading flag independently of verbosity. Derive access once from the invocation snapshot, before
  constructing a release client. Keep help, usage failures, legacy and sample routes outside release setup.
- Preserve the installer's [repository and cache binding](../spec.md#repository-and-cache-binding) offline. Substitute a
  refusing `ReleaseSource`, keeping the chosen home and rehearsal reply. Map `SourceError::Offline` to the exact online
  install hint. Keep the selected dispatch refusal's expected directory and exit.
- Run existing missing-selection and cache-miss tests, including the installer hint regression, and the manual target
  probe and refusal offline. Update root help, route guidance and the change note.

## Acceptance

- Flag order, repetition, an overriding flag, unset, empty, `0`, `1` and invalid native values follow the capture table.
  Invalid input exits `2` with the accepted values; controls and bad syntax need no host: `winter:unit-test`.
- Offline and rejected settings never construct the live client, including its DNS and proxy paths. Capture failures
  exit `126`, and named exact installation still needs no working directory: `winter:unit-test`.
- Each control alone and both together yield zero proxy, API and asset requests. Cached exact install and dispatch
  succeed; missing exact and selected installs give actionable hints without staging or editing defaults:
  `winter:service-test`.
- A malformed matching override fails before cache lookup, even on a hit, without disclosing its value. Bare install
  ignores override values. Only a matching key, including an empty one, adds `env -u <key>` to the ordinary retry
  command. The launcher environment stays intact: `winter:unit-test`.
- After disabling offline mode, the printed command populates the cache dispatch searched despite a valid or malformed
  exported override. The next offline dispatch runs that official build: `winter:service-test`.
- Repeat an exact rehearsal offline. Only the matching fork's cache satisfies it. Official and second-fork copies cannot
  mask a miss; the failure retains the rehearsal source, reported home and retry instructions: `winter:service-test`.
- The leading flag is consumed, native tails are untouched and no offline variable is synthesized. Explicit groups reach
  neither Python nor a PATH decoy: `winter:service-test`, `winter:sample-test`.
- The isolated target probe and refusal still work: `winter:manual`. The note passes `winter:notes-check`.

## Out of scope

`first-launch` adds the unselected `use` hint when that command is available.
