---
name: define-on-the-board
external: github:c5xlabs/winter-fleet#3203
depends-on:
  - sentinels-page
---

# Define a sentinel in a form

Adds the board's form for a sentinel's definition. Delivers the form half of `product:definition-file` and
`product:manage-sentinels`. Spec [surfaces.md](../spec/surfaces.md#board-and-runner-page);
[mockup](../mockups/hub-setup.html). Absent while the flag is off.

## Change

- `sentinels/new` and `sentinels/{id}/edit` edit every key of the definition. The identities offered are those the
  person may use.
- Side panels show which runners could serve it and what it will be able to do, from the dry run.
- A save with an old version says so and keeps the draft.

## Acceptance

- A definition holding every key opens with each setting shown and saves as `unchanged` (`web:unit-test-scoped`).
- Faults from the hub show beside their fields (`web:unit-test-scoped`).
- An identity the person may not use is not offered (`web:unit-test-scoped`).
- The form, its panels, and its faults have stories (`web:story-render`).
