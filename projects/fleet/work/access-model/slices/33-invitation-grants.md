---
name: invitation-grants
depends-on:
  - role-routes
code:
  - blizzard/src/blizzard/hub/api/invitations.py::create_invitation
  - blizzard/src/blizzard/hub/auth/service.py::AuthService
  - blizzard/src/blizzard/wire/invitation.py::InvitationCreateRequest
---

# Inviting into a role and a project

Lets an invitation carry any role, in one project if wished, and change it before it is accepted. It delivers the
invitation half of `product:role-replacement` and `product:area-grants` from the invitation rows of
[surfaces.md](../spec/surfaces.md) §HTTP and [reach.md](../spec/reach.md) §Granting. The new fields and the edit are
behind `project-access`.

## Change

- `POST /invitations` takes `role_id` and `project_id`. `PATCH /invitations/{id}` changes the role of one not yet
  settled.
- Accepting one into a project makes the person a member with that grant and no tenant-wide role.
- The link already sent stays good.

## Acceptance

- A person who opens a link sent before its role changed joins with the new role, in the area it named. Verify with
  `blizzard:component-test-scoped`.
- Changing an accepted, revoked, or expired invitation answers 409, and nobody invites beyond their own reach. Verify
  with `blizzard:component-test-scoped`.
- A project invitation's person reaches that project alone. Verify with `blizzard:component-test-scoped`.
