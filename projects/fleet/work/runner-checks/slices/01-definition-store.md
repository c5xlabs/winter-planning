---
name: definition-store
code:
  - blizzard/src/blizzard/hub/store/internal/repository_record_store.py::RepositoryRecordStore
  - blizzard/src/blizzard/hub/domain/config/repositories.py::ConfiguredRepository
---

# Store scoped check definitions

Build [Domain and Data](../spec/definitions.md) for `product:repository-checks`, `product:link-checks` and
`product:workspace-checks` under `engineering:definition-scope`.

## Change

- Register a migrated-schema definition race in `scripts/check_hub_uow_postgres.py`.

- Add the reversible hub revision for all three owners and tenant-scoped collection reads and writes.
- Validate definitions and merge by slug, preserving origin, whole replacements and independent revisions.
- Provide the consistent active-owner read for `engineering:selection-snapshot` without exposing a route yet.

## Acceptance

- `blizzard:unit-test-scoped` (`tests/unit/hub/domain/config/test_check_definitions.py`): verify exact slug grammar,
  blank commands, policy defaults and link precedence, including override removal after a base edit.
- `blizzard:component-test-scoped` (`tests/component/hub/store/internal/test_check_definitions.py`,
  `src/blizzard/hub/store/migrations/tests/`): migrate existing owners up and empty collections down; preserve checks
  across unrelated writes and isolate tenants, retired owners and projects without links.
- `blizzard:postgres-uow-concurrency`: racing writes against one revision yield one success, one conflict and one
  revision increment.
