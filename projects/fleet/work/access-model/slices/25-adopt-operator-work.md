---
name: adopt-operator-work
external: github:c5xlabs/winter-fleet#3076
depends-on:
  - accountable-record
code:
  - blizzard/src/winter_fleet/hub/auth/service.py::AuthService
  - blizzard/src/winter_fleet/hub/domain/tenancy/administration.py::TenantAdministration
  - blizzard/src/winter_fleet/hub/api/admin_tenants.py::router
---

# The operator's work finds its person

Passes work from before sign-in to a member, and lets a hub administrator name another. It delivers the closing rule of
`product:no-sign-in` and the choice in `product:carry-over`, from `adopt_operator_work` in [store.md](../spec/store.md)
§Migration and the carry-over route of [surfaces.md](../spec/surfaces.md) §HTTP.

## Change

- At each boot with sign-in on, and when a tenant gains its first admin, whatever answers to `operator` passes to the
  member the carry-over rule picks. A tenant with no members keeps it waiting.
- A first admin may come by a role change, an accepted invitation, the claim of the configured superuser, or the
  tenant's creation, and each adopts in its own transaction.
- `POST /admin/tenants/{id}/carry-over` moves everything last written as carried over to the person named.

## Acceptance

- Work made with sign-in off answers to the highest-placed member after the hub restarts with it on, a second boot
  writes nothing, and an empty tenant's work passes to its first admin, by each of the four ways one comes. Verify with
  `blizzard:component-test-scoped`.
- The admin route moves carried-over work only, refuses anyone but a hub administrator, and refuses a person who is no
  member. Verify with `blizzard:component-test-scoped`.
- A hub with sign-in off ingests, promotes, and runs a chunk with nobody set up as a member, and adopts it once sign-in
  is on. Verify with `blizzard:service-test-scoped`.
