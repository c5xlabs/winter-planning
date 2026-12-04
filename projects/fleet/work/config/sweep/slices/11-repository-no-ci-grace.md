---
name: repository-no-ci-grace
code:
  - blizzard/src/blizzard/hub/domain/actions/check_observations.py::eligibility
  - blizzard/src/blizzard/hub/domain/config/repositories.py::RepositoryFields
  - blizzard/src/blizzard/hub/domain/delivery/flows.py::LandingTerms
  - blizzard/src/blizzard/hub/api/config.py
---

# Repository no-CI grace

Makes how long a commit with no CI checks waits before escalating a repository field ([records.md](../spec/records.md)).
Delivers part of `product:constants-promoted` and `engineering:record-field-default`.

## Change

- `no_ci_grace_seconds` on the repository record, nullable, default `600`, carried end to end as `allow_no_ci` was: the
  record's API and wire models, both config document versions' entries and export paths, its CLI option with a `--clear`
  form, its setup form, a nullable column in one hub revision, an allowance in `contracts/compat/allowances.toml`, a
  change note, and its account in the record's deployment page.
- `LandingTerms` captures it on a visit's first turn, and `eligibility` takes it as `grace` in place of `GRACE`; the
  `missing_checks` text names the value in force.

## Acceptance

- A repository with the field set escalates a commit with no checks after that long, and one without after 600 s:
  `blizzard:unit-test-scoped`.
- A visit in flight keeps the term it captured: `blizzard:unit-test-scoped`.
- Export then apply round-trips the field, and null exports as today: `blizzard:component-test-scoped`.
- The revision walks up and down and the allowance is recorded: `blizzard:store-contract`, `blizzard:compat`.
- The form carries the field: `web:unit-test-scoped`.
