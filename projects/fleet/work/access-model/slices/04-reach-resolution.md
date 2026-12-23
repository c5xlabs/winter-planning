---
name: reach-resolution
external: github:c5xlabs/winter-fleet#2989
depends-on:
  - role-grant-records
code:
  - blizzard/src/winter_fleet/hub/auth/models.py::ResolvedIdentity
  - blizzard/src/winter_fleet/hub/api/auth_session.py::granted
  - blizzard/src/winter_fleet/hub/api/me.py::me
  - blizzard/src/winter_fleet/wire/me.py::MeResponse
---

# A caller's reach

Resolves each signed-in request to a `Principal` whose reach is read from its grants. It builds `Area`, `Role`, `Grant`,
`Reach`, and `Principal` of [reach.md](../spec/reach.md) §Domain, the seam every later caller kind extends, for
`product:area-grants`, `engineering:reach-is-the-overlap`, and `product:no-sign-in`.

## Change

- `Reach` answers `verbs_in`, `allows`, `covers`, `where`, `includes`, and `meet`. A tenant-only verb counts at the
  tenant alone.
- `Principal` carries the accountable `user_id`, how the caller came (`Via`, with `Session` its only kind), the identity
  if any, the met reach, and the hub permissions. The existing union alias of that name in the session module is
  renamed.
- With sign-in off, the caller is `operator`, with every verb at the tenant.
- `GET /me` adds `grants`, `reach`, and `sign_in`; `role` and `permissions` keep describing the tenant-wide grant, and
  `role` is `pending` for a member who holds none, never null ([surfaces.md](../spec/surfaces.md) §HTTP).
- A grant whose person holds no membership counts for nothing.
- Today's gates compare the tenant-wide part of the reach, so every answer is as before.

## Acceptance

- A project role adds to the tenant-wide one inside its project only; a tenant-only verb in a project grant counts
  nowhere; `meet` allows a verb only where both sides do. Verify with `blizzard:unit-test-scoped`.
- A person who is `admin` in one tenant and `guest` in another has each reach in its own tenant, and a member with no
  tenant-wide grant resolves to their projects alone. Verify with `blizzard:component-test-scoped`.
- With sign-in off, `GET /me` answers the operator with every verb and `sign_in` false, and nobody is a member. Verify
  with `blizzard:component-test-scoped`.
- A member with no tenant-wide grant still reads as acting in their tenant on the released board and clients: no
  released response property became nullable. Verify with `blizzard:compat` and `web:unit-test-scoped`.
- The schema, the web client, and the change note are current. Verify with `blizzard:openapi-drift`, `web:client-drift`,
  and `blizzard:change-notes`.
