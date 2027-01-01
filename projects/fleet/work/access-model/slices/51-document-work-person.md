---
name: document-work-person
external: github:c5xlabs/winter-fleet#3207
depends-on:
  - cli-people-work
  - board-work-person
  - board-members
  - offer-start-enforcement
---

# Operator docs for work and its person

Explains who work answers to and what to do when they leave. It covers `product:accountable-user`, `product:handover`,
`product:checked-at-start`, and `product:no-sign-in` as built.

## Change

- A page says who a chunk and a cadence answer to, how that passes on, what happens when the person leaves, and how to
  find and hand over what waits.
- It covers carried-over work, naming another person for it, and turning sign-in on.
- It says how to turn enforcement on and off with `winter hub admin settings set`, and that editing the file does
  neither once the hub holds a value for the setting.
- The chunk and cadence pages link to it, and the upgrade page sends an operator there before turning enforcement on.

## Acceptance

- Every command, route, setting, and event the page names exists, and every reference resolves. Verify with
  `blizzard:docs-references`.
