---
name: report-contract
---

# Encode and validate the check report

Implement the versioned [report Domain](../spec/report.md#domain) for `product:check-artifact`, `product:output-tail`
and `product:empty-selection` under `engineering:visit-result`.

## Change

- Add shared report values, tail decoding and a deterministic outcome reducer independent of transport.
- Validate identity, uniqueness, exit and timeout combinations, summary and aggregate outcome.

## Acceptance

- `blizzard:unit-test-scoped` (`tests/unit/wire/test_check_report.py`): an empty report passes with exactly
  `No checks run`; silent successes count, a timeout or nonzero exit survives later successes and output prose never
  controls the route.
- `blizzard:unit-test-scoped` (`tests/unit/wire/test_check_report.py`): reject duplicate identities, inconsistent
  booleans, invalid versions and forged summaries; round-trip workspace and same-name repository results with separate
  truncated tails.
