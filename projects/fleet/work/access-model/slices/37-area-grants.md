---
name: area-grants
external: github:c5xlabs/winter-fleet#3120
depends-on:
  - narrowed-refusals
  - narrowed-garden-reads
  - roles-and-identities
  - narrowed-chunk-views
  - narrowed-export
  - project-reorder
  - runner-sessions
code:
  - blizzard/src/winter_fleet/hub/api/members.py::list_members
  - blizzard/src/winter_fleet/hub/api/members.py::grant_membership
  - blizzard/src/winter_fleet/wire/user.py::MemberView
---

# Granting a role in an area

Grants and revokes a member's role in the tenant or in one project. It delivers `product:area-grants` and
`product:granting` through the API from the member rows of [surfaces.md](../spec/surfaces.md) §HTTP, with a member named
as `assume:grant-by-username` has it. Its new routes are behind `project-access`, and it waits for every read, the
stream, reordering, and the runner's sign-in to keep to a project (`decision:access-model/landing`).

## Change

- `PUT` and `DELETE /members/{user}/grants/{area}` set or revoke one grant. Revoking a member's last one leaves them a
  member.
- The member list answers to anyone with `user:manage` somewhere, with each grant, its role and area, and what the
  caller may do to it. A project's manager sees that project's grants and holders only.
- `PUT /members/{user}` also takes a role's id, refused while the flag is off. The deprecated user routes take the same
  gates and rules.

## Acceptance

- A tenant-wide guest made `admin` of `blizzard` changes its configuration and only watches `winter`; a member granted
  only `winter` works there. Verify with `blizzard:component-test-scoped`.
- `blizzard`'s admin makes a member, named by username, a contributor there, and is refused a tenant-wide role and one
  in `winter`; an unknown username answers "no such member". Verify with `blizzard:component-test-scoped`.
- `blizzard`'s admin sets the branch of its repository link, and is refused adding a link, with the same answer whether
  or not the repository exists, changing the repository, and adding a work source. Verify with
  `blizzard:component-test-scoped`.
- `blizzard`'s admin lists `blizzard`'s grants and nobody else's. Verify with `blizzard:component-test-scoped`.
- In a tenant with a project whose slug is `tenant`, that project's admin grants nothing outside it by that word. Verify
  with `blizzard:component-test-scoped`.
- With the flag off the two routes answer 404, and a grant already made still counts. Verify with
  `blizzard:component-test-scoped`.
- The schema, the web client, the clients' bound contract, and the change note are current, and the additions are no
  break. Verify with `blizzard:openapi-drift`, `web:client-drift`, `fleet-cli:slice`, `blizzard:compat`, and
  `blizzard:change-notes`.
