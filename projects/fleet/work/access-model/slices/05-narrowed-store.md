---
name: narrowed-store
code:
  - blizzard/src/blizzard/hub/tenancy.py::StoreScope
  - blizzard/src/blizzard/hub/store/scoped.py::ScopedStatements
  - blizzard/src/blizzard/hub/store/tenant_guard.py::TenantStatementGuard
  - blizzard/src/blizzard/foundation/store/key_scoping.py::KeyedStatements
---

# The store narrows to projects

Lets a store scope name the projects it may read, beside its tenant. It builds [visibility.md](../spec/visibility.md)
§The narrowed store for `engineering:area-in-the-store`: every tenant table declares how a project is reached from it,
and one mechanism adds the predicate. Nothing opens a narrowed scope yet.

## Change

- `StoreScope` gains `projects`, all of them by default. Each tenant table declares its `reach`, and the schema gate
  fails one that does not.
- `ScopedStatements` adds the declared predicate on a narrowed scope and nothing on one that covers all projects.
- The statement guard raises on a narrowed statement that lacks its predicate, and a write on a narrowed scope raises
  `NarrowedWrite`.
- In `blizzard-context`, `bzh:tenant-scoped-store` is amended: a project may narrow a read scope, declared once per
  table.

## Acceptance

- For each kind of `reach`, a narrowed read returns exactly the named projects' rows, and an empty set returns none.
  Verify with `blizzard:component-test-scoped`.
- A statement on an unnarrowed scope is the same text as before. Verify with `blizzard:unit-test-scoped`.
- The schema gate fails a table without `reach`, and the guard fails an unpredicated narrowed statement and a narrowed
  write. Verify with `blizzard:unit-test-scoped`.
- Narrowed list reads use an index, on SQLite and PostgreSQL. Verify with `blizzard:component-test-scoped`.
- The amended rule resolves and lints. Verify with `blizzard-context:reference-lint` and
  `blizzard-context:markdown-lint`.
