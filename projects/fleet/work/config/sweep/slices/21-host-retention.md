---
name: host-retention
depends-on:
  - settings-reference
  - worker-liveness
code:
  - blizzard/src/blizzard/runner/lifecycle/retention.py::RetentionPrune
  - blizzard/src/blizzard/runner/store/internal/outbound_store.py::OutboundStore
  - blizzard/src/blizzard/runner/store/internal/lease_liveness_store.py::LeaseLivenessStore
  - blizzard/src/blizzard/runner/store/internal/execution_observation_store.py::ExecutionObservationStore
  - blizzard/src/blizzard/runner/store/internal/host_external_usage_store.py::ExternalUsageStore
external: github:paul-gross/blizzard#2777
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
  `docs/deployment/runner-settings.md`, a row in the knob list, and a change note (`engineering:knob-account`).
- Each store's `prune_*` takes the window as an argument, as the worker stdout sweep does, and `RetentionPrune.run`
  passes it from `ctx.config`.
- The host parse refuses `retention.heartbeat_days` that does not exceed `workers.hung_after_seconds`, naming both keys.
- The usage-limit window stays pinned.
- blizzard-context states the pair's refusal in `domain/operations.md` in the same change (`bzh:owed-claims-landed`).

## Acceptance

- Each configured window prunes only rows eligible under that store's existing rules, preserving newest rows where
  required, the outbound pending floor, and submissions for unclosed leases: `blizzard:component-test-scoped`.
- A host write that puts heartbeat retention at or below the hung cutoff is refused naming both keys:
  `blizzard:unit-test-scoped`.
- No code reference to `_OUTBOUND_RETENTION_WINDOW`, `_HEARTBEAT_RETENTION_WINDOW`,
  `_EXECUTION_OBSERVATION_RETENTION_WINDOW`, `_EXTERNAL_USAGE_SAMPLE_RETENTION_WINDOW`,
  `_CREDENTIAL_RENEWAL_RETENTION_WINDOW` remains, and comments and tests naming it are updated: `blizzard:typecheck`.
- The keys are in the host contract: `blizzard:config-contract`, `blizzard:contract-drift`.
- Each new key has its row and its account, and the knob list guard passes: `blizzard:docs-references`.
- The change note is present: `blizzard:change-notes`.
