---
name: colour-hub-panes
external: github:paul-gross/blizzard#2916
depends-on:
  - role-tokens
  - palette-check
code:
  - blizzard/web/projects/hub/src/app/runners/fleet-runner-row.ts::FleetRunnerRow
  - blizzard/web/projects/hub/src/app/settings/hub-settings/hub-setting-field.ts::HubSettingField
---

# Colour pass over the hub's gardening, setup, settings, and fleet screens

Moves the hub's garden, setup, settings, and runners stylesheets onto the tokens `role-tokens` added, toward
`engineering:colour-roles`; follows `decision:ui-design-language/colour-by-role` and
`decision:ui-design-language/gold-is-emphasis`, and applies the spec's gold table.

## Change

- Each stylesheet in scope names colour through role, `--viz-*`, surface and edge tokens, and `--black`; a `color-mix()`
  names a role.
- Gold stays only on identifiers, row subjects, and headline numbers; versions and dates take `--c-meta`, a fleet runner
  row's runner name `--c-emphasis`, and a changed or unsaved setting `--c-accent` and `--c-accent-wash`.
- The settings table of contents' current link moves from gold to `--c-selected`
  (`decision:ui-design-language/selection-colour`), and the runner brake and setup callouts take `--c-warn`.
- Every stylesheet in scope leaves `PALETTE_EXEMPT_FILES`.

## Acceptance

- The gate passes with none of the scope's stylesheets exempt (`web:structural-gate`).
- The gardening, setup, settings, and fleet screens read gold only where the gold table allows, a fleet runner row
  naming its runner in `--c-emphasis` and the table of contents' current link in `--c-selected`, at `phone` and
  `desktop` (`web:manual-board`).
