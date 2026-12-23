---
name: invitation-grants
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
- The link already sent stays good.

## Acceptance

- A person who opens a link sent before its role changed joins with the new role, in the area it named. Verify with
  `blizzard:component-test-scoped`.
- Changing an accepted, revoked, or expired invitation answers 409, and nobody invites beyond their own reach. Verify
  with `blizzard:component-test-scoped`.
- A project invitation's person reaches that project alone. Verify with `blizzard:component-test-scoped`.
- With the flag off, an invitation naming a project and `admin` makes nobody anything. Verify with
  `blizzard:component-test-scoped`.
