---
name: worker-liveness
depends-on:
  - settings-reference
code:
  - blizzard/src/blizzard/runner/leases/activity.py::Liveness
  - blizzard/src/blizzard/runner/leases/activity.py::LocalLeaseService
  - blizzard/src/blizzard/runner/lifecycle/reap.py::ReapSweep
  - blizzard/src/blizzard/runner/lifecycle/resume_intents.py::ResumeIntents
  - blizzard/src/blizzard/runner/lifecycle/execution_observation.py::ExecutionObservationSweep
  - blizzard/src/blizzard/runner/api/leases.py::_view
external: github:paul-gross/blizzard#2776
---

# Worker liveness cutoffs

Makes when a silent worker counts as hung, and when a live one is flagged for no progress, host settings
([inventory.md](../spec/inventory.md) §Host). Delivers part of `product:constants-promoted` and
`engineering:one-read-path`.

## Change

- `workers.hung_after_seconds` (default `3600`) and `workers.no_progress_after_seconds` (default `900`), `pass`
  `INTEGER` keys. Each key is declared in `runner/config_keys.py`, parsed in `runner/host_config.py`, carried by
  `HostSettingsReader._resolve`'s copy-forward so a record write reaches it, exported to `contracts/config/host.json`,
  and given its account in `docs/deployment/runner-settings.md`, a row in the knob list, and a change note
  (`engineering:knob-account`).
- Reap, resume marking, the lease service, and the leases API read the hung cutoff from the host's settings in force;
  the no-progress warning and its message read the other key.
- `EXECUTION_OBSERVATION_INTERVAL` stays in code.
- Until `host-retention` makes heartbeat retention a key, the host parse refuses a hung cutoff at or above the fixed
  one-day heartbeat window, so no host file this slice admits is refused when that pair lands.
- blizzard-context states each cutoff as a setting with today's default in `domain/operations.md` (the 15-minute
  no-progress flag) in the same change (`bzh:owed-claims-landed`).

## Acceptance

- A hung cutoff of one day or more is refused: `blizzard:unit-test-scoped`.
- A lease silent past the configured cutoff is reaped, and one inside it runs on: `blizzard:unit-test-scoped`.
- Resume marking at startup and the leases API judge with the same configured value: `blizzard:unit-test-scoped`.
- The no-progress warning fires at the configured time and names it: `blizzard:unit-test-scoped`.
- No code reference to `HEARTBEAT_STALENESS_THRESHOLD`, `NO_PROGRESS_THRESHOLD` remains, and comments and tests naming
  it are updated: `blizzard:typecheck`.
- The keys are in the host contract: `blizzard:config-contract`, `blizzard:contract-drift`.
- Each new key has its row and its account, and the knob list guard passes: `blizzard:docs-references`.
- The change note is present: `blizzard:change-notes`.
