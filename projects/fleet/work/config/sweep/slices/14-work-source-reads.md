---
name: work-source-reads
code:
  - blizzard/src/blizzard/hub/work_sources/held_reads.py::HeldReads
  - blizzard/src/blizzard/hub/work_sources/internal/client.py::WorkSourceClient
  - blizzard/src/blizzard/hub/work_sources/internal/factory.py::WorkSourceEntry
  - blizzard/src/blizzard/hub/domain/config/work_sources.py::WorkSourceFields
---

# Work-source read tuning

Makes how long a fetched work item is reused, and a work-source call's timeout, work-source fields
([records.md](../spec/records.md)). Delivers part of `product:constants-promoted` and
`engineering:record-field-default`.

## Change

- `held_for_seconds` and `timeout_seconds` on the work-source record, nullable, defaults `300` and `30.0`, carried end
  to end: the record's API and wire models, both config document versions' entries and export paths, its CLI option with
  a `--clear` form, its setup form, a nullable column in one hub revision, an allowance in
  `contracts/compat/allowances.toml`, a change note, and its account in the record's deployment page.
- `HeldReads.binding` takes the hold per source in `WorkSourceEntry.built`; `GitHubWorkSource` passes the timeout on
  each request. The tenant's shared client keeps its default.
- `held_for_seconds` 0 holds nothing.

## Acceptance

- A read inside the configured hold is served from the hold, and one after it is fetched: `blizzard:unit-test-scoped`.
- A call outliving the configured timeout fails: `blizzard:unit-test-scoped`.
- Export then apply round-trips both fields: `blizzard:component-test-scoped`.
- The revision walks up and down and the allowance is recorded: `blizzard:store-contract`, `blizzard:compat`.
