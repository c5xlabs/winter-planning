---
name: hub-sweep-intervals
depends-on:
  - settings-reference
code:
  - blizzard/src/blizzard/hub/app.py::_sweep_interval
  - blizzard/src/blizzard/hub/app.py::Sweep
  - blizzard/src/blizzard/hub/domain/work_items/closure.py::close_intent_is_due
  - blizzard/src/blizzard/hub/settings/wiring.py::live_close_drain_interval
external: github:paul-gross/blizzard#2760
---

# Hub sweep intervals

Makes the four fixed hub sweep intervals settings ([inventory.md](../spec/inventory.md) §Hub). Delivers part of
`product:constants-promoted`, `engineering:today-defaults`, and `engineering:one-read-path`, and removes the close-drain
pair named by `engineering:sweep-pairs`.

## Change

- `sweeps.event_derivation.interval_seconds`, `sweeps.close_drain.interval_seconds`,
  `sweeps.tenant_teardown.interval_seconds`, and `sweeps.cadence.interval_seconds` are `pass` keys beside each sweep's
  `mode`. Each key is declared in `hub/config_keys.py`, parsed in `hub/config.py`, exported to
  `contracts/config/hub.json`, and given a web settings catalog entry, its account in `docs/deployment/hub-settings.md`,
  a row in the knob list, and a change note (`engineering:knob-account`).
- `_sweep_interval` reads each from the pass's config, and `Sweep.all`'s `interval_key` map names them, so a committed
  change wakes the sweep as it does for `annotation_interval_seconds`.
- The close-drain retry base reads `sweeps.close_drain.interval_seconds`; `CLOSE_DRAIN_BACKOFF_BASE_SECONDS` and the
  test pinning it equal to the interval go.
- Sweep modes stay `boot` keys.

## Acceptance

- Each sweep runs at its key's interval and wakes early when the key changes: `blizzard:unit-test-scoped`.
- With the close-drain interval moved, the first retry delay of a failed close equals it: `blizzard:unit-test-scoped`.
- No code reference to `EVENT_DERIVATION_INTERVAL_SECONDS`, `CLOSE_DRAIN_INTERVAL_SECONDS`,
  `TENANT_TEARDOWN_INTERVAL_SECONDS`, `CADENCE_INTERVAL_SECONDS`, `CLOSE_DRAIN_BACKOFF_BASE_SECONDS` remains, and
  comments and tests naming it are updated: `blizzard:typecheck`.
- The keys are in the hub contract: `blizzard:config-contract`, `blizzard:contract-drift`.
- The catalog covers exactly the hub's live keys: `web:unit-test-scoped` on `hub-settings-catalog.model.spec.ts`.
- Each new key has its row and its account, and the knob list guard passes: `blizzard:docs-references`.
- The change note is present: `blizzard:change-notes`.
