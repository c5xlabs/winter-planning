---
name: define-sentinels
depends-on:
  - definition-parser
  - epic:agent-access
code:
  - blizzard/src/winter_fleet/auth_core/__init__.py::Permission
  - blizzard/src/winter_fleet/hub/auth/permissions.py::ROLE_PERMISSIONS
---

# Define a sentinel

Adds sentinels to the hub's store and the routes that define and read them, behind the epic's flag. Delivers
`product:tenant-defined`, the file half of `product:definition-file`, and the verb of `product:sentinel-verb`. Spec
[definition.md](../spec/definition.md#domain) and [surfaces.md](../spec/surfaces.md#http); flag
`decision:sentinel-agents/behind-a-flag`.

## Change

- Declares the `fleet` flag `sentinels`, off, and guards these routes with it.
- `sentinel:edit` joins `Permission` and `TENANT_ONLY`, held by `admin`.
- Adds `sentinels`, `sentinel_definitions`, and `sentinel_wake_kinds`, and writes the person a sentinel answers to.
- Adds `GET /`, `PUT /` with `dry_run`, `GET /{id}`, `GET /{id}/definition`, and `PUT /{id}/definition` under
  `/api/sentinels`. The dry run answers the outcome and the faults.
- Defining needs `may_act_as`; changing needs `covers` over the old grant and the new. Seeing one takes `fleet:view` in
  the identity's whole area, and anyone else gets 404.
- An identity a live sentinel acts as is in use.

## Acceptance

- A new tenant lists no sentinel (`blizzard:component-test-scoped`).
- A definition given twice answers `created`, then `unchanged`; reading it back as YAML and giving that answers
  `unchanged` too (`blizzard:component-test-scoped`).
- A document with a mistake answers 422 with its faults, and the stored definition and version stay as they were
  (`blizzard:component-test-scoped`).
- A save with an old `ETag` answers 409 (`blizzard:component-test-scoped`).
- A contributor is refused every write; a member granted only `winter` gets 404 for a sentinel whose identity reaches
  the tenant and sees one that reaches only `winter`; someone who may not act as the identity cannot define with it
  (`blizzard:component-test-scoped`).
- With the flag off each route answers 404 naming it (`blizzard:component-test-scoped`, `blizzard:flag-lifecycle`).
- The contracts regenerate as additions (`blizzard:openapi-drift`, `blizzard:store-contract`, `web:client-drift`,
  `blizzard:compat`).

## Out of scope

- The dry run's `runners` and `acts_with`: `seat-states`.
- Moving a queue when the lifetime scope changes: `change-lifetime-scope`.
