---
name: board-members
depends-on:
  - member-handover
  - area-grants
  - invitation-grants
  - board-reach
code:
  - blizzard/web/projects/hub/src/app/settings/members/members-page.ts::MembersPage
  - blizzard/web/projects/hub/src/app/settings/members/members-list.ts::MembersList
---

# Members and their grants

Shows every grant a member holds, and asks who takes over when one is removed. It delivers the member half of
`product:access-on-the-board` and the board half of `product:handover` from `settings/members` in
[surfaces.md](../spec/surfaces.md) §Board.

## Change

- Each member lists their grants, each a role and an area. With `project-access` on, a manager adds, changes, or revokes
  one, and invites into a role and a project.
- Removing a member shows how many chunks and cadences answer to them and asks who takes over, with leaving it waiting a
  choice. This needs no flag.
- A project's manager finds the page with that project's grants, and adds a member by typing a username.

## Acceptance

- A tenant admin makes a member `contributor` in `winter` alone, and the entry shows that role and area. Verify with
  `blizzard:ui-scoped`.
- Removing a member shows the counts, hands the work over or leaves it waiting, and refuses no one silently. Verify with
  `blizzard:ui-scoped`.
- Controls follow `assignable_role_ids`, `revocable`, and `removable`, and with the flag off only today's controls show.
  Verify with `web:unit-test-scoped`.
- The page reads at desktop and phone widths. Verify with `web:story-render` and `web:shell-sweep`.
