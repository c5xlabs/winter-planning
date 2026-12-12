---
name: definition-api
depends-on: [definition-store]
code:
  - blizzard/src/blizzard/hub/api/repositories.py::get_repository
  - blizzard/src/blizzard/hub/api/projects.py::list_repository_links
---

# Expose check collections

Deliver the HTTP [Interfaces](../spec/definitions.md#interfaces) for `product:repository-checks`, `product:link-checks`
and `product:workspace-checks` with `engineering:definition-scope`.

## Change

- Land owner precedence, default `always`, workspace restrictions and edit refusals in
  `blizzard-context:/domain/projects.md` with the API component cases below (`bzh:owed-claims-landed`).

- Register operation-specific problems and include the API change note under `blizzard/changes/README.md`.

- Register reads and conditional mutations on all owner paths with existing permissions and typed problems.

- Return local and effective rows after each mutation. Publish OpenAPI and generated board client together.

## Acceptance

- `blizzard:component-test-scoped` (`tests/component/hub/api/test_checks_api.py`): exercise creation, override,
  replacement and deletion across two projects; verify stale and duplicate conflicts, malformed fields, missing local
  rows and unchanged state on refusal.
- `blizzard:component-test-scoped` (`tests/component/hub/api/test_checks_api.py`): deny runner principals, unauthorized
  edits and cross-tenant lookups; verify serialized problems include instance.
- `blizzard:change-notes`: cover the new Setup routes in this change.
- `blizzard:openapi-drift` and `web:client-drift`: all operations and error shapes match their clients.
