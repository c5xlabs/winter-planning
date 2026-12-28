---
name: invitation-grants
external: github:c5xlabs/winter-fleet#3120
depends-on:
  - area-grants
code:
  - blizzard/src/winter_fleet/hub/api/invitations.py::create_invitation
  - blizzard/src/winter_fleet/hub/auth/service.py::AuthService
  - blizzard/src/winter_fleet/wire/invitation.py::InvitationCreateRequest
---

# Inviting into a role and a project

Lets an invitation carry any role, in one project if wished, and change it before it is accepted. It delivers the
invitation half of `product:role-replacement` and `product:area-grants` from the invitation rows of
[surfaces.md](../spec/surfaces.md) §HTTP and [reach.md](../spec/reach.md) §Granting. The new fields and the edit are
behind `project-access`.

## Change

- `POST /invitations` takes `role_id` and `project_id`, and exactly one of `role` and `role_id`. With the flag off a
  request that carries either is refused, never read without it. `PATCH /invitations/{id}` changes the role of one not
  yet settled.
- Accepting one into a project makes the person a member with that grant and no tenant-wide role.
- Someone who is already a member and accepts one into a project gains its role there, and never loses a verb
  (`decision:access-model/invite-a-member`).
- The link already sent stays good.

## Acceptance

- A person who opens a link sent before its role changed joins with the new role, in the area it named. Verify with
  `blizzard:component-test-scoped`.
- Changing an accepted, revoked, or expired invitation answers 409, and nobody invites beyond their own reach. Verify
  with `blizzard:component-test-scoped`.
- A project invitation's person reaches that project alone. Verify with `blizzard:component-test-scoped`.
- A tenant-wide guest who accepts `contributor` in `winter` works there and watches the rest as before; `winter`'s admin
  who accepts the same stays its admin; and a tenant-wide admin loses nothing. Verify with
  `blizzard:component-test-scoped`.
- With the flag off, an invitation naming a project and `admin` makes nobody anything. Verify with
  `blizzard:component-test-scoped`.
- The schema, the web client, the clients' bound contract, and the change note are current, and the additions are no
  break. Verify with `blizzard:openapi-drift`, `web:client-drift`, `fleet-cli:slice`, `blizzard:compat`, and
  `blizzard:change-notes`.
