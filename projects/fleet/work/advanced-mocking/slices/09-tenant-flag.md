---
name: tenant-flag
external: github:paul-gross/blizzard#2596
depends-on:
  - apply-engine
---

# `--tenant`

Builds `fixture apply --tenant` of spec [Tenants](../spec/fixture-format.md#tenants) and
[CLI](../spec/fixture-format.md#cli) on `apply-engine`'s ledger and tenant header. It serves
`product:fixture-reconcile`'s side-effect exception for a new tenant: its `default` project and `standard` urgency are
adopted as `apply-engine` adopts the env's first tenant's.

## Change

- `fixture apply` and `fixture check` take `--tenant <name>`. The apply looks the tenant up by name through
  `GET /api/admin/tenants` and, when there is none, creates it through `POST /api/admin/tenants {name}`; `fixture check`
  creates none.
- The apply records the tenant's id in the ledger under its name and finds it there on a rerun, since blizzard does not
  refuse a second tenant of the same name.
- Every tenant call of the apply sends that tenant's id in `X-Blizzard-Tenant`.

## Acceptance

- Applied with `--tenant fresh`, the env shell creates in that new tenant the mock forge, its secret and credential, and
  the toy repositories' sources and repositories, linked to its `default` with `toy-api` landing first; an issue filed
  on the mock forge then ingests into it (`blizzard-mock:e2e`).
- A rerun finds the tenant through the ledger, creates no second tenant of the name, and writes nothing.
- Once the hub holds two open tenants, an apply into either succeeds, with no `409 tenant_required`.
- `fixture check --tenant fresh` on a hub with no such tenant creates none.
