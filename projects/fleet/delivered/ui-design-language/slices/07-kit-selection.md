---
name: kit-selection
external: github:paul-gross/blizzard#2918
depends-on:
  - colour-fleet-library
  - colour-hub-board
  - colour-hub-panes
  - colour-runner
code:
  - blizzard/web/projects/fleet/src/lib/kit/kit-tab.ts::KitTab
  - blizzard/web/projects/fleet/src/lib/kit/kit-select.ts::KitSelect
  - blizzard/web/projects/fleet/src/lib/kit/kit-combobox.ts::KitCombobox
  - blizzard/web/projects/fleet/src/lib/kit/kit-badge.ts::KitBadge
---

# Kit selected states, and the retired exemption list

Moves the kit's own colour onto roles and retires `PALETTE_EXEMPT_FILES`, completing `engineering:colour-roles` and
`engineering:palette-check`; follows `decision:ui-design-language/selection-colour` and
`decision:ui-design-language/warn-hue`.

## Change

- The kit's selected and active states (`KitTab`, `KitSelect`, chips, menu radios, `KitCombobox`) move from gold to
  `--c-selected`, the `waiting` and `takeover` badge tones take `--c-warn`, and no kit stylesheet names `--amber-hi`.
- `PALETTE_EXEMPT_FILES`, now empty, is retired with its check.

## Acceptance

- The gate passes with no exemption list, and fails a kit stylesheet naming `--amber-hi` (`web:structural-gate`).
- Each kit part's selected or active story shows `--c-selected`, and the badge stories `--c-warn`
  (`web:manual-workshop`).
- The hub's tabs, selects, chips, and badges show cyan selection and the warning hue at `phone` and `desktop`
  (`web:manual-board`), as do the runner app's (`web:manual-panel`).
