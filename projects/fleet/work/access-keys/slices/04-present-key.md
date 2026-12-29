---
name: present-key
external: github:c5xlabs/winter-fleet#3141
depends-on:
  - key-record
  - tenant-key-lifetime
code:
  - blizzard/src/winter_fleet/hub/api/auth_session.py::tenant_for_request
  - blizzard/src/winter_fleet/hub/api/auth_session.py::resolve_identity
  - blizzard/src/winter_fleet/hub/api/me.py::me
  - blizzard/src/winter_fleet/hub/api/idp.py::authorize
  - blizzard/src/winter_fleet/hub/api/trace_continuation.py::principal_check
---

# A key admitted as a caller

Resolves a `wfk_` bearer to a `Principal` on every request ([Presenting a key](../spec.md#presenting-a-key)). Delivers
`engineering:key-checked-every-call`, `product:key-acts-as`, and the per-call half of `product:key-bounded-by-person`,
through [the one check](../../access-model/spec/reach.md#the-check).

## Change

- Tenant admission reads a key after machine credentials and the session cookie, judges its expiry, its end, and its
  tenant, and builds the principal from the grants as they stand. Nothing is cached.
- `GET /api/me` answers a key with its own tenant and reach. Every other hub-level route, and `GET /api/auth/authorize`,
  refuses one.
- `GET /api/keys/self` is added with its gate, `key_itself()`, which joins the gate census.
- A traceparent sent with a live key is continued, as a session's is.
- With sign-in off a `wfk_` bearer answers `409 sign-in-disabled`. `last_used_at` is written at most once a minute per
  key.
- While the flag is off a `wfk_` bearer is an unknown bearer, as today.

## Acceptance

- A tenant admin's key limited to `guest` in `winter` reads `winter`, is refused a change there, and gets a 404 for
  `blizzard` (`blizzard:component-test-scoped`).
- A key for an identity reaches exactly what the identity reaches. Narrowing the identity's grant narrows the key at its
  next call (`blizzard:component-test-scoped`).
- A verb its person lacks, once added to the identity, is refused to the key, and its other verbs go on working
  (`blizzard:component-test-scoped`).
- An expired, an ended, and an unknown key each answer their own 401, and a header naming another tenant of its person
  answers 404 (`blizzard:component-test-scoped`).
- The cookie wins over a key. A key is refused at `authorize` and at each hub-level route but `GET /api/me`
  (`blizzard:component-test-scoped`).
- Two calls within a minute write `last_used_at` once (`blizzard:component-test-scoped`).
- A request with a traceparent joins that trace under a live key, and starts its own under an expired one
  (`blizzard:component-test-scoped`).
- With sign-in off, and with the flag off, a `wfk_` bearer gets the answer the spec and the flag's decision give it
  (`blizzard:component-test-scoped`).
- The OpenAPI document, the board's client, and the clients' bound contract match, and the change note names the flag
  (`blizzard:openapi-drift`, `web:client-drift`, `fleet-cli:slice`, `blizzard:change-notes`).

## Out of scope

- Issuing a key, which `key-routes` does. Tests here store one through the repository.
