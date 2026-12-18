---
name: colour-runner
external: github:paul-gross/blizzard#2917
depends-on:
  - role-tokens
  - palette-check
---

# Colour pass over the runner app

Moves the runner app's stylesheets onto the tokens `role-tokens` added, toward `engineering:colour-roles`; follows
`decision:ui-design-language/colour-by-role` and `decision:ui-design-language/gold-is-emphasis`, and applies the spec's
gold table.

## Change

- Each stylesheet in scope names colour through role, `--viz-*`, surface and edge tokens, and `--black`; a `color-mix()`
  names a role.
- Gold stays only on identifiers, row subjects, and headline numbers; versions and dates take `--c-meta`, and a runner's
  name is `--c-emphasis` only where the row is the runner.
- Every stylesheet in scope leaves `PALETTE_EXEMPT_FILES`.

## Acceptance

- The gate passes with none of the scope's stylesheets exempt (`web:structural-gate`).
- The runner app's panels read gold only where the gold table allows, at `phone` and `desktop` (`web:manual-panel`).
