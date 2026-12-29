---
name: prove-project-wall
external: github:c5xlabs/winter-fleet#3146
depends-on:
  - narrowed-chunk-views
  - narrowed-export
  - project-reorder
  - runner-sessions
  - area-grants
  - roles-and-identities
  - role-moves
  - invitation-grants
  - config-apply-verbs
---

# Proof: a project is a wall

Proves the whole boundary from outside, with `project-access` on and grants made through the API. It covers
`product:project-areas`, `product:no-project-leaks`, `product:tenant-records`, and `engineering:area-in-the-store`
across every surface at once.

## Change

- A service test builds a tenant with two projects, real runners working in both, and a person granted one of them, and
  collects everything that person can read.
- The test walks the routes the hub declares, each with a request the test declares for it. A route with none fails, so
  one added later cannot be missed.
- It collects the person's answers twice, with `blizzard` at rest and after work there, and compares them.
- It changes no behaviour.

## Acceptance

- No answer, live update, export, or refusal the person receives holds an id, slug, name, or count from the other
  project, and none differs between the two, beyond what `decision:access-model/inferred-facts` accepts. A seeded name
  and a seeded count each fail the test. Verify with `blizzard:service-test-scoped`.
- The person is refused a runner's sign-in, works in their own project, and loses their stream when the grant is
  revoked. Verify with `blizzard:service-test-scoped`.
- An admin, a contributor, and a guest in a store migrated from the revision before this epic reach exactly what they
  reached, and the guest also the backlog. Verify with `blizzard:component-test-scoped`.
