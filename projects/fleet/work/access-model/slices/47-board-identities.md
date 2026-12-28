---
name: board-identities
external: github:c5xlabs/winter-fleet#3130
depends-on:
  - roles-and-identities
  - board-reach
---

# Automation identities on the board

Adds the settings page for automation identities. It delivers the identity half of `product:access-on-the-board` and
`product:one-grant-shape` from `settings/identities` in [surfaces.md](../spec/surfaces.md) §Board. The page is behind
`project-access`.

## Change

- Each identity shows its role and area with the same component a member's grant uses, and what acts as it.
- A manager creates, renames, regrants, and removes one. A refused removal names what still acts as it.

## Acceptance

- A project admin sees only their project's identities, creates one, narrows it, and removes it. Verify with
  `blizzard:ui-scoped`.
- An identity's grant and a member's are one component. Verify with `web:unit-test-scoped` and `web:story-render`.
- With the flag off the page and its entry are absent. Verify with `web:unit-test-scoped`.
