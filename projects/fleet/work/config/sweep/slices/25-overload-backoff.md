---
name: overload-backoff
depends-on:
  - settings-reference
code:
  - blizzard/src/blizzard/runner/leases/overload.py::OverloadStreak
  - blizzard/src/blizzard/runner/leases/overload.py::backoff_delay
  - blizzard/src/blizzard/runner/throttle/overload.py::OverloadContext
external: github:paul-gross/blizzard#2781
---

# Overload backoff

Makes the backoff after a provider reports overload runner settings ([inventory.md](../spec/inventory.md) §Runner).
Delivers part of `product:constants-promoted` and the overload pair of `engineering:sweep-pairs`.

## Change

- `runner[].overload.backoff_base_seconds` (`60`), `runner[].overload.backoff_cap_seconds` (`900`), and
  `runner[].overload.attempts` (`5`), `pass` `INTEGER` keys. Each key is declared in `runner/config_keys.py`, parsed in
  `runner/host_config.py::_own_tables` onto `RunnerConfig`, projected in `settings_values()`, exported to
  `contracts/config/host.json`, and given its account in `docs/deployment/runner-settings.md`, a row in the knob list,
  and a change note (`engineering:knob-account`).
- `OverloadContext` gains the runner's config; `OverloadStreak.next_fact` and `backoff_delay` take the three values, and
  the throttle's log fields name the configured limit.
- The runner parse refuses a cap below the base, naming both keys.
- blizzard-context states the backoff as settings and the pair's refusal in `domain/execution/throttling.md` in the same
  change (`bzh:owed-claims-landed`).

## Acceptance

- The waits double from the configured base up to the configured cap, and the configured attempt falls through to the
  ordinary failure path: `blizzard:unit-test-scoped`.
- A write with the cap below the base is refused naming both keys: `blizzard:unit-test-scoped`.
- No code reference to `BACKOFF_BASE_SECONDS`, `BACKOFF_CAP_SECONDS`, `BACKOFF_LIMIT` remains, and comments and tests
  naming it are updated: `blizzard:typecheck`.
- The keys are in the host contract: `blizzard:config-contract`, `blizzard:contract-drift`.
- Each new key has its row and its account, and the knob list guard passes: `blizzard:docs-references`.
- The change note is present: `blizzard:change-notes`.
