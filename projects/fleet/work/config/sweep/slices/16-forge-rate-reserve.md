---
name: forge-rate-reserve
depends-on:
  - settings-reference
code:
  - blizzard/src/blizzard/hub/forge/budget.py::ForgeBudgets
  - blizzard/src/blizzard/hub/forge/budget.py::_admits
  - blizzard/src/blizzard/hub/forge/wiring.py::forge_budgets
  - blizzard/src/blizzard/hub/domain/config/forges.py::ForgeFields
external: github:paul-gross/blizzard#2772
---

# Forge rate reserve

Makes the share of a forge's rate budget held back from lower-priority callers forge fields
([records.md](../spec/records.md)). Delivers part of `product:constants-promoted`, `engineering:record-field-default`,
and the forge pair of `engineering:sweep-pairs`.

## Change

- `rate_reserve_watching_pct` and `rate_reserve_sweeping_pct` on the forge record, nullable, defaulting to
  `DEFAULT_RATE_RESERVE` (`20` and `40`), carried end to end: the record's API and wire models, both config document
  versions' entries and export paths, its CLI option with a `--clear` form, its setup form, an allowance in
  `contracts/compat/allowances.toml`, a change note, its account in the record's deployment page, and a row in the knob
  list; `forges` gains two nullable columns in one hub revision.
- `ForgeBudgets.admit` looks up the forge's `RateReserve` by `forge_id` on each admit and passes it to
  `_admits(priority, reading, reserve)`, which compares `remaining * 100` with `limit * pct`, equal to today's
  arithmetic at the defaults.
- The forge record's validation refuses, at create, patch, clear, and config apply, a write leaving the effective
  sweeping share below the effective watching share, a null side reading its default, or either outside `0..100`, naming
  both fields.
- blizzard-context states the refusal in the forge's statement under `blizzard-context:/domain/` in the same change
  (`bzh:owed-claims-landed`).

## Acceptance

- At the defaults, every admit decision matches today's across a table of remaining and limit values:
  `blizzard:unit-test-scoped`.
- Moved reserves on one forge admit and refuse at the configured shares, while a second forge keeps the defaults:
  `blizzard:unit-test-scoped`.
- A write breaking the pair is refused, and the refusal names both fields; setting watching to 50 with sweeping unset is
  refused: `blizzard:unit-test-scoped`.
- Export then apply round-trips both fields, and a record without it exports as today: `blizzard:component-test-scoped`.
- Clearing both fields returns the record to the default: `blizzard:component-test-scoped`.
- The CLI option sets both fields and its `--clear` form clears it: `blizzard:component-test-scoped`.
- The setup form carries the field: `web:unit-test-scoped`.
- The CLI and client contracts carry the change: `blizzard:cli-contract`, `web:client-drift`.
- The hub revision walks up and down: `blizzard:unit-test-scoped` on `test_migrations.py`; the store matches its schema:
  `blizzard:store-contract`, `blizzard:contract-drift`.
- The added fields are additive and the allowance is recorded: `blizzard:openapi-drift`, `blizzard:compat`.
- Each new key has its row and its account, and the knob list guard passes: `blizzard:docs-references`.
- The change note is present: `blizzard:change-notes`.
