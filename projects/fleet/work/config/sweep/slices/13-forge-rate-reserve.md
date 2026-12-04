---
name: forge-rate-reserve
code:
  - blizzard/src/blizzard/hub/forge/budget.py::ForgeBudgets
  - blizzard/src/blizzard/hub/forge/budget.py::_admits
  - blizzard/src/blizzard/hub/forge/wiring.py
  - blizzard/src/blizzard/hub/domain/config/forges.py::ForgeFields
---

# Forge rate reserve

Makes the share of a forge's rate budget held back from lower-priority callers forge fields
([records.md](../spec/records.md)). Delivers part of `product:constants-promoted`, `engineering:record-field-default`,
and the forge pair of `engineering:sweep-pairs`.

## Change

- `rate_reserve_watching_pct` and `rate_reserve_sweeping_pct` on the forge record, nullable, defaults `20` and `40`,
  carried end to end: the record's API and wire models, both config document versions' entries and export paths, its CLI
  option with a `--clear` form, its setup form, a nullable column in one hub revision, an allowance in
  `contracts/compat/allowances.toml`, a change note, and its account in the record's deployment page.
- `ForgeBudgets` looks up a `RateReserve` by `forge_id` on each admit; `_admits` compares `remaining * 100` with
  `limit * pct`, which equals today's arithmetic at the defaults.
- A write with sweeping below watching, or either outside `0..100`, is refused naming both fields.

## Acceptance

- At the defaults, every admit decision matches today's across a table of remaining and limit values:
  `blizzard:unit-test-scoped`.
- Moved reserves admit and refuse at the configured shares: `blizzard:unit-test-scoped`.
- A write breaking the pair is refused: `blizzard:unit-test-scoped`.
- The revision walks up and down and the allowance is recorded: `blizzard:store-contract`, `blizzard:compat`.
