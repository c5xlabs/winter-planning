---
name: repository-no-ci-grace
depends-on:
  - settings-reference
code:
  - blizzard/src/blizzard/hub/domain/actions/check_observations.py::eligibility
  - blizzard/src/blizzard/hub/domain/config/repositories.py::RepositoryFields
  - blizzard/src/blizzard/hub/domain/delivery/flows.py::LandingTerms
  - blizzard/src/blizzard/hub/api/config.py::export_config
external: github:paul-gross/blizzard#2770
---

# Repository no-CI grace

Makes how long a commit with no CI checks waits before escalating a repository field ([records.md](../spec/records.md)).
Delivers part of `product:constants-promoted` and `engineering:record-field-default`.

## Change

- `no_ci_grace_seconds` on the repository record, nullable, defaulting to `DEFAULT_NO_CI_GRACE_SECONDS` (`600`), carried
  end to end as `allow_no_ci` was: the record's API and wire models, the config document entry that apply and
  `GET /api/config/export/full` use (the legacy `GET /api/config/export` omits it, so no compat allowance is needed),
  its CLI option with a `--clear` form, its setup form, a change note, its account in the record's deployment page, and
  a row in the knob list.
- `repositories` and `flow_submission_terms` each gain a nullable column in one hub revision.
- `LandingTerms` captures the field on a visit's first turn, and `eligibility` takes it as `grace` in place of `GRACE`;
  the `missing_checks` text names the value in force.

## Acceptance

- A repository with the field set escalates a commit with no checks after that long, while another repository without it
  waits 600 s: `blizzard:unit-test-scoped`.
- A visit in flight keeps the term it captured: `blizzard:unit-test-scoped`.
- No code reference to `GRACE` remains, and comments and tests naming it are updated: `blizzard:typecheck`.
- Export then apply round-trips the field, and a record without it exports as today: `blizzard:component-test-scoped`.
- Clearing the field returns the record to the default: `blizzard:component-test-scoped`.
- The CLI option sets the field and its `--clear` form clears it: `blizzard:component-test-scoped`.
- The setup form carries the field: `web:unit-test-scoped`.
- The CLI and client contracts carry the change: `blizzard:cli-contract`, `web:client-drift`.
- The hub revision walks up and down: `blizzard:unit-test-scoped` on `test_migrations.py`; the store matches its schema:
  `blizzard:store-contract`, `blizzard:contract-drift`.
- The added fields are additive and need no allowance: `blizzard:openapi-drift`, `blizzard:compat`.
- Each new key has its row and its account, and the knob list guard passes: `blizzard:docs-references`.
- The change note is present: `blizzard:change-notes`.
