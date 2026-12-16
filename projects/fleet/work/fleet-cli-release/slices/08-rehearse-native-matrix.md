---
name: rehearse-native-matrix
external: github:paul-gross/blizzard#2880
depends-on:
  - smoke-native-packages
  - check-role-formulas
  - collect-client-inventory
  - prove-clean-install
---

# Rehearse the complete native matrix without publishing

Build [staged proof](../spec.md#staged-proof) for `engineering:tagged-clients`, `engineering:client-archives`,
`engineering:combined-inventory` and `engineering:client-installation`. Exercise `product:published-clients` and
`product:install-either-client` before the switch under `decision:fleet-cli-release/inventory-cutover`.

## Change

- Add the read-only reusable packaging workflow and its pull-request rehearsal, including tool setup, native jobs,
  isolated formulas, preflight with the staged pins and the aggregate collector.
- Register and document `fleet-cli:release-evidence` in `blizzard-context` under
  [operator handoff](../spec.md#operator-handoff).
- Keep the tag workflow disconnected. Pin all external actions and isolate artifact names by run and source.

## Acceptance

- `blizzard:ci-workflows` and `blizzard:unit-test-scoped`: workflow syntax and guards establish the exact native matrix,
  triggers (including a prompt-only change), permissions, dependencies and failure propagation. No rehearsal publishes.
- `blizzard:ci` and `fleet-cli:release-evidence`: all four PR jobs build the synthetic candidate with notices, run both
  packaged roles, pass the formula lifecycle and exercise both launcher sources over loopback. Collection receives
  exactly eight checked pairs. A skipped target cannot count as a successful proof.
