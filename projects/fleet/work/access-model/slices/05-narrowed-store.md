---
name: narrowed-store
external: github:c5xlabs/winter-fleet#2990
code:
  - blizzard/src/winter_fleet/hub/tenancy.py::StoreScope
  - blizzard/src/winter_fleet/hub/store/scoped.py::ScopedStatements
  - blizzard/src/winter_fleet/hub/store/tenant_guard.py::TenantStatementGuard
  - blizzard/src/winter_fleet/foundation/store/key_scoping.py::KeyedStatements
  - blizzard/src/winter_fleet/hub/scopes/tenants.py::TenantContainers
  - blizzard/src/winter_fleet/hub/api/resolution.py::request_scope
---

# The store narrows to projects

Lets a store scope name the projects it may read, beside its tenant, and gives a request a way to hold one. It builds
[visibility.md](../spec/visibility.md) §The narrowed store for `engineering:area-in-the-store`: every tenant table
declares how a project is reached from it, and one mechanism adds the predicate. No route opens a narrowed scope yet.

## Change

- `StoreScope` gains `projects`, all of them by default. Each tenant table declares its `reach`, `Parent` included, and
  the schema gate fails one that does not, or that claims to be the tenant's while it hangs from a project's row.
- `ScopedStatements` adds the declared predicate on a narrowed scope and nothing on one that covers all projects.
- The statement guard raises on a narrowed statement that lacks its predicate, and `ScopedConnections` raises
  `NarrowedWrite` for a write on a narrowed scope, in production too.
- `NarrowedReads` opens beneath a request and holds read ports of its own types, proved on the chunk and project reads.
  The tenant's shared adapters are untouched, and a narrowed scope is refused where they are opened.
- In `blizzard-context`, `bzh:tenant-scoped-store` is amended: a project may narrow a read scope, declared once per
  table. The domain's project and tenancy pages, which say a project is never a wall, say instead that it is becoming an
  area and which reads keep to it.

## Acceptance

- For each kind of `reach`, a table two parents from its project included, a narrowed read returns exactly the named
  projects' rows, and an empty set returns none. Verify with `blizzard:component-test-scoped`.
- A dependency on a hidden chunk is not returned from either end. Verify with `blizzard:component-test-scoped`.
- Two requests at once in one tenant, one narrowed and one not, each read their own scope, whichever opens the tenant
  first. Verify with `blizzard:component-test-scoped`.
- A statement on an unnarrowed scope is the same text as before. Verify with `blizzard:unit-test-scoped`.
- The schema gate fails a table without `reach`, and the guard fails an unpredicated narrowed statement and a narrowed
  write. Verify with `blizzard:unit-test-scoped`.
- Each predicate that has no index to use is on a named list, which the roles and grants revision empties. This change
  adds no revision. Verify with `blizzard:unit-test-scoped` and `blizzard:store-contract`.
- The amended rule and pages resolve and lint. Verify with `blizzard-context:reference-lint`,
  `blizzard-context:markdown-lint`, and `blizzard-context:markdown-format`.
