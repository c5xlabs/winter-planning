---
name: sentinel-handover
external: github:c5xlabs/winter-fleet#3190
depends-on:
  - define-sentinels
---

# Hand sentinels over

Moves sentinels with the rest of a person's work when they leave or hand it over. Delivers the handover in
[definition.md](../spec/definition.md#domain) for `product:acts-within-access`. It builds on access-model's handover
(`decision:epics-build-on-parts`). Behind the flag.

## Change

- A handover moves the sentinels of the person it moves work from, on the same terms as chunks and cadences.

## Acceptance

- After a handover the sentinel answers to the new person, and a handover to someone whose reach does not cover the
  identity's grant is refused (`blizzard:component-test-scoped`).
