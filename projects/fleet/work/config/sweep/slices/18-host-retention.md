---
name: host-retention
depends-on:
  - worker-liveness
code:
  - blizzard/src/blizzard/runner/lifecycle/retention.py::RetentionPrune
  - blizzard/src/blizzard/runner/store/internal/outbound_store.py
  - blizzard/src/blizzard/runner/store/internal/lease_liveness_store.py
  - blizzard/src/blizzard/runner/store/internal/execution_observation_store.py
  - blizzard/src/blizzard/runner/store/internal/host_external_usage_store.py
---

# Host retention windows

Makes how long the runner keeps sent results, heartbeats, observations, usage samples, and renewal claims host settings
([inventory.md](../spec/inventory.md) §Host). Delivers part of `product:constants-promoted` and the heartbeat pair of
`engineering:sweep-pairs`.

## Change

- `retention.outbound_days` (`7`), `retention.heartbeat_days` (`1`), `retention.execution_observation_days` (`1`),
  `retention.usage_sample_days` (`1`), and `retention.credential_renewal_days` (`1`), `pass` `INTEGER` keys. Each key is
  declared in `runner/config_keys.py`, parsed in `runner/host_config.py`, carried by `HostSettingsReader._resolve`'s
  copy-forward so a record write reaches it, exported to `contracts/config/host.json`, and given its account in
  `docs/deployment/runner-settings.md` (`engineering:knob-account`), with a change note.
- Each store's `prune_*` takes the window as an argument, as the worker stdout sweep does, and `RetentionPrune.run`
  passes it from `ctx.config`.
- The host parse refuses `retention.heartbeat_days` that does not exceed `workers.hung_after_seconds`, naming both keys.
- The usage-limit window stays pinned.

## Acceptance

- Rows older than each configured window are pruned, and the newest row per key is kept as today:
  `blizzard:component-test-scoped`.
- A host write that puts heartbeat retention at or below the hung cutoff is refused naming both keys:
  `blizzard:unit-test-scoped`.
- The keys are in the host contract: `blizzard:config-contract`, `blizzard:contract-drift`.
