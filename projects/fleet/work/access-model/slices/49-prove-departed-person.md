---
name: prove-departed-person
external: github:c5xlabs/winter-fleet#3206
depends-on:
  - offer-start-enforcement
---

# Proof: a departed person's work stops and goes on

Proves removal and handover over a real hub and runner with `start_check = "enforce"`. It covers the acceptance of
`product:checked-at-start` and `product:handover` end to end.

## Change

- A service test removes a person at each point of a chunk's life: ready, building, between steps, in the landing line,
  and as a cadence's person.
- It changes no behaviour.

## Acceptance

- A member removed during a build sees it finish; neither its review nor its delivery starts until someone takes the
  chunk over, and then both do. Verify with `blizzard:service-test-scoped`.
- Nothing else of theirs starts, each chunk and cadence is marked as waiting, and a handover the next day lets them all
  go on. Verify with `blizzard:service-test-scoped`.
- A person who loses a verb and stays stops nothing. Verify with `blizzard:service-test-scoped`.
