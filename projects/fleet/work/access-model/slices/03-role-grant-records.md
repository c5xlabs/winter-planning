---
name: role-grant-records
external: github:c5xlabs/winter-fleet#2988
depends-on:
  - verb-vocabulary
code:
  - blizzard/src/winter_fleet/hub/auth/memberships.py::TenantMembers
  - blizzard/src/winter_fleet/hub/auth/service.py::AuthService
  - blizzard/src/winter_fleet/hub/auth/invitations.py::InvitationService
  - blizzard/src/winter_fleet/hub/domain/tenancy/administration.py::TenantAdministration
  - blizzard/src/winter_fleet/hub/store/schema.py::GLOBAL_TABLES
---

# Roles and grants in the store

Gives each tenant its own role rows and writes a grant beside every membership. It delivers the carried-over grants of
`product:carry-over` and the records of `product:roles`, from [store.md](../spec/store.md) §Tables and
[store.md](../spec/store.md) §Migration steps 1 and 2. Reads stay on `membership_facts` until `reach-resolution`.

## Change

- A revision adds `roles`, `role_verbs`, `grant_facts`, and the invitation columns, seeds the three built-in roles in
  every tenant, and writes each membership in force as a tenant-wide grant.
- Founding a tenant seeds its roles in the same transaction.
- Every path that writes a membership also writes its grant: a role change, a removal, an accepted invitation, the first
  admin, a new tenant's admin. A removal revokes every grant the person holds in the tenant, whatever its area. A new
  invitation stores its role's id.
- `membership_facts` keeps being written, so the release before still reads every member.

## Acceptance

- An upgrade stopped after any of its table changes or batches, and run again, ends as an unbroken one does, on SQLite
  and PostgreSQL. Verify with `blizzard:component-test-scoped` and `blizzard:postgres-migration-fixtures`.
- After the upgrade each member's grant names the role they held, with its `set_at` and `set_by`; running the migration
  again changes nothing, and the downgrade drops only what it added. Verify with `blizzard:component-test-scoped` and,
  on a populated PostgreSQL store, `blizzard:postgres-migration-fixtures`.
- A tenant created afterwards holds the three roles, and a deleted tenant leaves none of the new rows. Verify with
  `blizzard:component-test-scoped`.
- A removed member who also holds a project grant keeps neither, and regains nothing when they are added again. Verify
  with `blizzard:component-test-scoped`.
- The list of narrowed reads with no index to use is empty, on SQLite and PostgreSQL. Verify with
  `blizzard:component-test-scoped`.
- A census of the paths that write a membership fails one that writes no grant. Verify with `blizzard:unit-test-scoped`.
- The store contract is current and reports an expansion. Verify with `blizzard:store-contract` and `blizzard:compat`.
