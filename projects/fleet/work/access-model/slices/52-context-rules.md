---
name: context-rules
external: github:c5xlabs/winter-fleet#3207
depends-on:
  - prove-departed-person
  - prove-project-wall
  - offer-start-enforcement
  - role-moves
  - roles-and-identities
  - invitation-grants
  - config-apply-verbs
---

# The harness knows areas and people

Brings `blizzard-context` to the model as built. It serves `engineering:one-check`, `engineering:area-in-the-store`, and
`engineering:actors-by-user-id`, whose guards need a rule to cite, and `decision:access-model/project-areas`, which the
domain pages now contradict.

## Change

- The tenancy and project pages of the domain describe a project as an area reached by a grant, in place of the words
  that said it was becoming one, and describe roles, verbs, identities, and granting.
- The work, cadence, garden, claim, and pause pages say who work answers to, when a start is checked, and what happens
  to a chunk whose person has left.
- The architecture gains rules for a new tenant route's gate, its recorded act, the person behind a newly minted chunk,
  and a start's check, each naming the census that holds it.
- The verifiability matrix names the two proofs.

## Acceptance

- No page still calls a project only a lens, and every rule id resolves. Verify with `blizzard-context:reference-lint`
  and `blizzard-context:manual-reference-check`.
- A reader given only the harness places a new route's gate, act, and person correctly. Verify with
  `blizzard-context:manual-cold-eval`.
- The pages lint. Verify with `blizzard-context:markdown-lint`, `blizzard-context:markdown-format`, and
  `blizzard-context:registry-drift`.
