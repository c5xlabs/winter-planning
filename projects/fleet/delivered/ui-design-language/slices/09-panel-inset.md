---
name: panel-inset
external: github:paul-gross/blizzard#2920
code:
  - blizzard/web/projects/fleet/src/lib/kit/kit-panel.ts::KitPanel
  - blizzard/web/projects/hub/src/app/garden/routines/routine-panel.ts::FleetRoutinePanel
  - blizzard/web/projects/fleet/src/lib/chunk/chunk-detail/chunk-facts.ts::ChunkFacts
---

# Kit-owned panel inset

Gives `KitPanel` the inset of spec [Layout parts](../spec.md#layout-parts) and the inset tokens of
[Measures](../spec.md#measures), delivering `engineering:panel-inset`; follows
`decision:ui-design-language/kit-owns-inset`.

## Change

- `tokens.css` gains `--panel-inset-block` and `--panel-inset-inline`.
- `KitPanel` gains `inset`, on by default: its body takes the block and inline inset and its header bar the inline
  inset.
- Every `fleet-kit-panel` use under `web/projects/` outside the kit either drops its own body padding or sets `inset`
  false for an edge-to-edge body (a divided list, a master list, a body that scrolls itself); the routine panel's
  negative-margin offset and `ChunkFacts`' own padding go.
- A stylesheet this change leaves with no hue token or colour literal leaves `PALETTE_EXEMPT_FILES`, if the list still
  stands.

## Acceptance

- `KitPanel` sets its inset class with `inset` on and not with it off (`web:unit-test-scoped`).
- The panel's stories show body and header label aligned on one inset, and none with `inset` false
  (`web:manual-workshop`).
- The gardening panes, the chunk page, and the fleet view show one inset with no doubled padding at `phone` and
  `desktop` (`web:manual-board`), as do the runner app's panels (`web:manual-panel`).
