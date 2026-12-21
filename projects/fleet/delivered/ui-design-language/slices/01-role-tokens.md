---
name: role-tokens
external: github:paul-gross/blizzard#2912
---

# Role, data-visualisation, and black tokens

Adds the tokens of spec [Role tokens](../spec.md#role-tokens),
[Data-visualisation hues](../spec.md#data-visualisation-hues), and [Black](../spec.md#black) to `tokens.css` at the
spec's values, with no consumer yet, the seam `engineering:colour-roles` stands on. The palette gains the warning
family, `--orange`, per `decision:ui-design-language/warn-hue`.

## Change

- `tokens.css` gains the `--orange` family, every `--c-*` role, every `--viz-*` token, `--black`, and `--overlay-45`; no
  existing palette value changes and no stylesheet reads them yet.

## Acceptance

- Each new token resolves to the value the spec gives it (`web:unit-test-scoped`, beside the existing `tokens.spec.ts`).
- Every workshop story still renders (`web:story-render`).
