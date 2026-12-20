---
name: sentinel-standing
depends-on:
  - define-sentinels
---

# Pause, resume, remove, and hand over

Lets an operator pause, resume, and remove a sentinel, and moves sentinels with the rest of a person's work. Delivers
part of `product:manage-sentinels`. Spec [definition.md](../spec/definition.md#domain) and
[surfaces.md](../spec/surfaces.md#http). Behind the flag.

## Change

- Adds `sentinel_standing_facts`, `POST /{id}/pause`, `POST /{id}/resume`, and `DELETE /{id}`.
- A removed sentinel frees its name and its identity, and stays readable by id.
- A handover moves the sentinels of the person it moves work from, on the same terms as chunks and cadences.

## Acceptance

- Pausing shows who paused it and when, and resuming clears it (`blizzard:component-test-scoped`).
- A removed sentinel leaves the list, its name can be used again, and its identity can be removed
  (`blizzard:component-test-scoped`).
- After a handover the sentinel answers to the new person, and a handover to someone whose reach does not cover the
  identity's grant is refused (`blizzard:component-test-scoped`).
- A contributor who can see the sentinel is refused each act (`blizzard:component-test-scoped`).
