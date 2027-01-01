---
name: usage-guidance
external: github:c5xlabs/winter-fleet#3207
depends-on:
  - document-access
  - document-work-person
---

# Guidance for agents that use the hub

Tells an agent using Winter Fleet what its access means and how to read a refusal. It updates `blizzard-usage` for
`product:verbs`, `product:project-areas`, and `product:handover`.

## Change

- The connection page says that access is a role in an area, that a missing project may be one the person cannot reach,
  and that a refusal names the verb to ask for.
- The work pages cover finding what waits for a person, reading a chunk's acts, and grouping and reordering under their
  own verbs.
- The guidance hands granting and handover to the operator rather than teaching an agent to widen its own access.

## Acceptance

- Every command the pages name is in the exported CLI contracts. Verify by the comparison
  `blizzard-usage/CONTRIBUTING.md` §Verification declares.
- The pages pass that section's `dprint check` and `rumdl check`.
