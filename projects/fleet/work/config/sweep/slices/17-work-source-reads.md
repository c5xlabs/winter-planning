---
name: work-source-reads
depends-on:
  - settings-reference
code:
  - blizzard/src/blizzard/hub/work_sources/held_reads.py::HeldReads
  - blizzard/src/blizzard/hub/work_sources/internal/client.py::WorkSourceClient
  - blizzard/src/blizzard/hub/work_sources/internal/factory.py::WorkSourceEntry
  - blizzard/src/blizzard/hub/domain/config/work_sources.py::WorkSourceFields
external: github:paul-gross/blizzard#2773
---

# Work-source read tuning

Makes how long a fetched work item is reused, and a work-source call's timeout, work-source fields
([records.md](../spec/records.md)). Delivers part of `product:constants-promoted` and
`engineering:record-field-default`.

## Change

- `held_for_seconds` and `timeout_seconds` on the work-source record, nullable, defaults `300` and `30.0`, carried end
  to end: the record's API and wire models, both config document versions' entries and export paths, its CLI option with
  a `--clear` form, its setup form, an allowance in `contracts/compat/allowances.toml`, a change note, its account in
  the record's deployment page, and a row in the knob list; `work_sources` gains two nullable columns in one hub
  revision.
- `HeldReads.binding` takes the hold per source in `WorkSourceEntry.built`; each held entry records its source's hold,
  and `HeldReads._expire` expires it by that hold rather than one tenant-wide cutoff.
- `GitHubWorkSource` passes the timeout on each request. A null timeout reads `DEFAULT_WORK_SOURCE_TIMEOUT_SECONDS`,
  which the tenant's shared client is also constructed with.
- `held_for_seconds` 0 holds nothing.

## Acceptance

- A read inside the configured hold is served from the hold, and one after it is fetched: `blizzard:unit-test-scoped`.
- A call outliving the configured timeout fails: `blizzard:unit-test-scoped`.
- Setting the fields on one source leaves a second source at the defaults, and each source's held entries expire by its
  own hold: `blizzard:unit-test-scoped`.
- No code reference to `HELD_FOR`, `_TIMEOUT_SECONDS` remains, and comments and tests naming it are updated:
  `blizzard:typecheck`.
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
