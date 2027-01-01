---
name: edit-as-a-file
external: github:c5xlabs/winter-fleet#3203
depends-on:
  - define-on-the-board
---

# Edit a definition as a file on the board

Adds the file view beside the form, over the same draft. Delivers the rest of `product:definition-file`. Spec
[surfaces.md](../spec/surfaces.md#board-and-runner-page); [mockup](../mockups/hub-setup-file.html). Absent while the
flag is off.

## Change

- The form and the file are two views of one draft. Switching renders or parses it on the hub.
- A faulty file stays in the file view with its faults. Files can be opened from disk, with the instructions beside
  them.

## Acceptance

- A change in one view is there in the other, both ways (`web:unit-test-scoped`).
- A faulty file cannot be left for the form or saved, and names its mistake (`web:unit-test-scoped`).
- An instructions path whose file was not given is a fault (`web:unit-test-scoped`).
- The view and its faults have stories (`web:story-render`).
