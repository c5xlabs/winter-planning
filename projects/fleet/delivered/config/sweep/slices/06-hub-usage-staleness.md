---
name: hub-usage-staleness
depends-on:
  - host-settings-accounts
code:
  - blizzard/src/blizzard/hub/domain/runners/registration.py::EXTERNAL_USAGE_STALE_AFTER
external: github:paul-gross/blizzard#2762
---

# Hub usage staleness

Makes the age at which the hub calls a runner's usage reading stale a setting ([inventory.md](../spec/inventory.md)
§Hub). Delivers part of `product:constants-promoted` and `engineering:one-read-path`.

## Change

- `runner_usage_stale_after_seconds`, a `pass` `INTEGER`, default `900`. Each key is declared in `hub/config_keys.py`,
  parsed in `hub/config.py`, exported to `contracts/config/hub.json`, and given a web settings catalog entry, its
  account in `docs/deployment/hub-settings.md`, a row in the knob list, and a change note (`engineering:knob-account`).
- Every reader of `EXTERNAL_USAGE_STALE_AFTER` takes the value from the request's or pass's bound config.
- §Pairs gains the key and the runner's `subscription[].sample_interval_seconds`; each one's entry states that the
  runner must read usage more often than the hub calls it stale, and links to the other
  (`engineering:cross-daemon-accounts`).

## Acceptance

- A usage reading older than the configured value reads stale, and one younger does not: `blizzard:unit-test-scoped`.
- No code reference to `EXTERNAL_USAGE_STALE_AFTER` remains, and comments and tests naming it are updated:
  `blizzard:typecheck`.
- The keys are in the hub contract: `blizzard:config-contract`, `blizzard:contract-drift`.
- The catalog covers exactly the hub's live keys: `web:unit-test-scoped` on `hub-settings-catalog.model.spec.ts`.
- Each new key has its row and its account, and the knob list guard passes: `blizzard:docs-references`.
- The change note is present: `blizzard:change-notes`.
