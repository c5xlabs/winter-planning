---
name: hub-usage-staleness
code:
  - blizzard/src/blizzard/hub/domain/runners/registration.py::EXTERNAL_USAGE_STALE_AFTER
---

# Hub usage staleness

Makes the age at which the hub calls a runner's usage reading stale a setting ([inventory.md](../spec/inventory.md)
§Hub). Delivers part of `product:constants-promoted` and `engineering:cross-daemon-accounts` for its pair.

## Change

- `runner_usage_stale_after_seconds`, a `pass` `INTEGER`, default `900`, named beside `epic:advanced-mocking`'s
  `runner_offline_after_seconds`. Each key is declared in `hub/config_keys.py`, parsed in `hub/config.py`, exported to
  `contracts/config/hub.json`, given a web settings catalog entry, and given its account in
  `docs/deployment/hub-settings.md` (`engineering:knob-account`), with a change note.
- Every reader of `EXTERNAL_USAGE_STALE_AFTER` takes the value from the request's or pass's bound config.
- Its account states that it must stay above the runner's `subscription[].sample_interval_seconds`, and that account
  names this key in turn.

## Acceptance

- A usage reading older than the configured value reads stale, and one younger does not: `blizzard:unit-test-scoped`.
- The key is in the hub contract: `blizzard:config-contract`, `blizzard:contract-drift`.
- The catalog covers the key: `web:unit-test-scoped`.
- Both accounts name each other: `blizzard:docs-references`.
