---
name: subscription-usage-floor
depends-on:
  - settings-reference
code:
  - blizzard/src/blizzard/runner/throttle/floor.py::floor_answer
  - blizzard/src/blizzard/runner/throttle/gate.py::subscription_floor
  - blizzard/src/blizzard/runner/throttle/resample.py::FloorResampleTriggers
external: github:paul-gross/blizzard#2779
---

# Subscription usage-limit grace

Makes how long a usage-limit hold waits for a confirming reading, and the reset assumed when a limit names none,
subscription settings ([inventory.md](../spec/inventory.md) §Subscription). Delivers part of
`product:constants-promoted` and `engineering:one-read-path`.

## Change

- `subscription[].unconfirmed_grace_seconds` (default `3600`) and `subscription[].assumed_reset_seconds` (default
  `1800`), `pass` `INTEGER` keys on the subscription record. Each key is declared in `runner/config_keys.py`, parsed in
  `runner/host_config.py`, carried by `HostSettingsReader._resolve`'s copy-forward so a record write reaches it,
  exported to `contracts/config/host.json`, and given its account in `docs/deployment/runner-settings.md`, a row in the
  knob list, and a change note (`engineering:knob-account`).
- `floor_answer` takes both for the subscription it judges, from the runner gate and from the host's resample triggers.
- blizzard-context states each as a setting with today's default in `domain/execution/throttling.md` (the 30-minute
  fallback and the hour past reset) in the same change (`bzh:owed-claims-landed`).

## Acceptance

- A hold clears on the clock after the configured grace, and an unnamed reset is assumed at the configured time:
  `blizzard:unit-test-scoped`.
- The gate and the resample path judge the same subscription the same way: `blizzard:unit-test-scoped`.
- No code reference to `FLOOR_UNCONFIRMED_GRACE`, `FLOOR_NO_RESET_FALLBACK` remains, and comments and tests naming it
  are updated: `blizzard:typecheck`.
- The keys are in the host contract: `blizzard:config-contract`, `blizzard:contract-drift`.
- Each new key has its row and its account, and the knob list guard passes: `blizzard:docs-references`.
- The change note is present: `blizzard:change-notes`.
