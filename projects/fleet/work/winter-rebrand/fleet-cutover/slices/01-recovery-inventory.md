---
name: recovery-inventory
depends-on:
  - epic:winter-rebrand/client-adoption
  - epic:winter-rebrand/service-runtime
  - epic:winter-rebrand/repository-migration
---

# Capture the installation and its recovery inputs

Build the [operator journal](../spec.md#system) and [recovery set](../spec.md#data) for `product:upgrade-plan` and
`engineering:recovery-set` under `decision:winter-rebrand/runtime-names`.

## Change

- Match deployment pins and effective mounts to the hub backend, every host root, runner, key generation, session store,
  supervisor and previous pause reason. Store identifiers and checksums outside the restored volumes.
- Capture each effective client selection, cache, target and digest, including workspace pins. Retain the earlier
  selections and bytes and stage the verified published clients separately.
- Build `blizzard-infra:fleet-recovery` to inspect a disposable installation and verify a consistent recovery set.
  Include unresolved instructions, required owner access and availability of previous builds.

## Acceptance

- `blizzard-infra:fleet-recovery` detects an omitted host, wrong volume, missing key, active writer, unavailable
  rollback build or unresolved assignment. No secret appears in the report.
- `blizzard-infra:snapshot-ship` verifies the hosted database copy. `blizzard-infra:fleet-recovery` separately checks
  the companion files, host stores, credentials and ownership required to restore it.
