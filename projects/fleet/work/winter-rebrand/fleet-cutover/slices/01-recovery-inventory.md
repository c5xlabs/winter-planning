---
name: recovery-inventory
depends-on:
    - epic:winter-rebrand/service-runtime
  - epic:winter-rebrand/repository-migration
---

# Capture the installation and its recovery inputs

Build the [operator journal](../spec.md#system) and [recovery set](../spec.md#data) for `product:upgrade-plan` and
`engineering:recovery-set` under `decision:winter-rebrand/runtime-names` and `decision:winter-rebrand/infra-names`.

## Change

- Match deployment pins and effective mounts to the hub backend, every host root, runner, key generation, session store,
  supervisor and previous pause reason. Store identifiers and checksums outside the restored volumes.
- Record every hub and host trace collector, and the saved trace queries, boards and triggers the trace rename breaks.
- Classify each setting and path against the settings map: product settings that take `WH_` or `WR_` names, and the
  deployment repository's `BLIZZARD_` installer and updater settings, roots and paths that stay.
- Capture each effective client selection, cache, target and digest, including workspace pins. Retain the earlier
  selections and bytes and stage the verified published clients separately.
- Build `blizzard-infra:fleet-recovery` to inspect a disposable installation and verify a consistent recovery set.
  Include open work that still calls older commands, required owner access and availability of previous builds.

## Acceptance

- `blizzard-infra:fleet-recovery` detects an omitted host, wrong volume, missing key, active writer, unavailable
  rollback build, missing owner access or open work that still calls a removed command. No secret appears in the report.
- `blizzard-infra:fleet-recovery` checks the stopped hub store together with the companion files, host stores,
  credentials and ownership required to restore it.
- `blizzard-infra:fleet-recovery` reports each setting's classification and the inventoried trace collectors and saved
  trace consumers, and flags an unclassified setting.
