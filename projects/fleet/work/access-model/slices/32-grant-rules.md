---
name: grant-rules
external: github:c5xlabs/winter-fleet#3079
depends-on:
  - one-gate
code:
  - blizzard/src/winter_fleet/hub/auth/memberships.py::membership_change_refusal
  - blizzard/src/winter_fleet/hub/auth/memberships.py::assignable_roles
  - blizzard/src/winter_fleet/hub/auth/memberships.py::revocable
  - blizzard/src/winter_fleet/hub/auth/invitations.py::InvitationService
---

# The rules of granting

Puts every rule about who may grant, revoke, invite, and remove in one place, over reach instead of role rank. It builds
the refusal functions of [reach.md](../spec/reach.md) §Granting for `product:granting` and moves today's member and
invitation routes onto them.

## Change

- `hub/auth/grants.py`, which holds the grant facts, also judges a grant, an invitation, a removal, a role's edit, and
  an identity, inside the identity transaction on rows it read, and says whether a caller may have something act as an
  identity. The `AutomationIdentity` type arrives with these rules; no table or route holds one yet.
- Changing a member's tenant-wide role, removing a member, and inviting ask these rules, by the deprecated user routes
  too, and so do the choices a member's view offers. With the built-in roles the answers are as today's.
- A hub administrator keeps the exceptions they have now.

## Acceptance

- Each refusal fires on its own case and in the stated order: one's own grant, a missing `user:manage`, a person who is
  no member, someone who holds a verb the actor lacks, a role beyond the actor, the last admin. Verify with
  `blizzard:unit-test-scoped`.
- A member whose role holds `user:manage` and not `graph:edit` cannot remove an admin, and an admin of every project
  with no tenant-wide role cannot invite or remove anyone. Verify with `blizzard:component-test-scoped`.
- Two admins removing each other leave one. Verify with `blizzard:postgres-uow-concurrency`.
- Today's tests of the member and invitation routes pass unchanged; those that call the replaced rule directly move to
  the new one. Verify with `blizzard:component-test-scoped`.
- In a tenant with no admin a hub administrator still grants any role. Verify with `blizzard:component-test-scoped`.
