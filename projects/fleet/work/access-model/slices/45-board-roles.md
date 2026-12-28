---
name: board-roles
external: github:c5xlabs/winter-fleet#3130
depends-on:
  - role-moves
  - board-reach
---

# The roles grid

Adds the settings page where a tenant's roles are read and changed. It delivers the role half of
`product:access-on-the-board` from `settings/roles` in [surfaces.md](../spec/surfaces.md) §Board. The page is behind
`project-access`.

## Change

- The grid shows roles across and verbs down, each verb with what it allows and where it can be held.
- A tenant's manager creates, renames, edits, moves, and removes a role, and sees who holds it. A refused move or
  removal names each holder and why.
- A cell the hub does not list as editable is disabled, `admin`'s whole column included. A project's manager sees the
  grid and cannot change it.

## Acceptance

- A tenant admin creates a role, ticks its verbs, renames it, moves its holders, and removes it. Verify with
  `blizzard:ui-scoped`.
- `admin`, and a verb the viewer lacks, cannot be changed, and a project's manager changes nothing. Verify with
  `web:unit-test-scoped`.
- The grid reads at desktop and phone widths with many roles, in both themes. Verify with `web:story-render` and
  `web:shell-sweep`.
- With the flag off the page and its entry are absent. Verify with `web:unit-test-scoped`.
