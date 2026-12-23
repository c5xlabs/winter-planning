---
name: prove-project-wall
depends-on:
  - narrowed-chunk-views
  - narrowed-export
  - project-reorder
  - runner-sign-in
  - area-grants
  - identity-routes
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
- The test walks the routes the hub declares, so a route added later is covered without an edit.
- It changes no behaviour.

## Acceptance

- No answer, live update, export, or refusal the person receives holds an id, slug, name, or count from the other
  project, beyond what `decision:access-model/inferred-facts` accepts, and a seeded leak fails the test. Verify with
  `blizzard:service-test-scoped`.
- The person is refused a runner's sign-in, works in their own project, and loses their stream when the grant is
  revoked. Verify with `blizzard:service-test-scoped`.
- An admin, a contributor, and a guest in a store migrated from the revision before this epic reach exactly what they
  reached, and the guest also the backlog. Verify with `blizzard:component-test-scoped`.
