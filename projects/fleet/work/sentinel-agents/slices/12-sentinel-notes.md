---
name: sentinel-notes
external: github:c5xlabs/winter-fleet#3197
depends-on:
  - sentinel-credential
  - run-one-event
---

# Notes carried between wakes

Adds a seat's notes, which each conversation opens with and the sentinel rewrites. Delivers
`product:notes-between-wakes` and the correction in `product:manage-sentinels`; shaped by
`decision:sentinel-agents/fresh-each-wake`. Spec [wakes.md](../spec/wakes.md#notes). Behind the flag.

## Change

- Adds `sentinel_notes`, and `GET` and `PUT /{id}/notes`. From the sentinel, `PUT` saves to the wake in hand.
- A wake closed as finished makes its saved notes the seat's. One cut short discards them.
- `take` hands over the notes and their revision. A close that would overwrite an operator's correction answers
  `notes_conflict` and commits nothing.
- The notes have an area of their own, as the spec says.
- The first message gains the notes, between the instructions and the wake. On `notes_conflict` the driver gives the
  model both texts once, then keeps the operator's.

## Acceptance

- A conversation cut short on its sixth wake is followed by one that opens with the notes of the fifth, on any runner
  (`blizzard:component-test-scoped`).
- Notes over 16 KiB are refused with their size (`blizzard:component-test-scoped`).
- A correction made while the sentinel works answers `notes_conflict` with both texts' revision, and a close with
  `notes_revision` null keeps the operator's (`blizzard:component-test-scoped`).
- Narrowing the identity to `winter` does not show older tenant-wide notes to a member granted only `winter`
  (`blizzard:component-test-scoped`).
- The mock hub answers the conflict (`blizzard-mock:unit-test-scoped`).
- After a change of `lifetime_scope`, the notes of the old seats stay readable and are not merged
  (`blizzard:component-test-scoped`).
- A conflict is merged by the same conversation, and a second one keeps the operator's text
  (`blizzard:component-test-scoped`).
