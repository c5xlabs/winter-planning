---
name: measure-tokens
external: github:paul-gross/blizzard#2923
code:
  - blizzard/web/projects/fleet/src/lib/kit/kit-dialog.ts::KitDialog
  - blizzard/web/projects/fleet/src/lib/kit/kit-prose-block.ts::KitProseBlock
  - blizzard/web/projects/fleet/src/lib/kit/kit-markdown.ts::KitMarkdown
  - blizzard/web/projects/hub/src/app/garden/runs/run-delta.ts::FleetRunDelta
  - blizzard/web/projects/hub/src/app/garden/routines/routine-panel.ts::FleetRoutinePanel
  - blizzard/web/projects/hub/src/app/garden/findings/finding-panel.ts::FleetFindingPanel
  - blizzard/web/projects/hub/src/app/garden/proposals/proposal-panel.ts::FleetProposalPanel
---

# Prose measure and named dialog widths

Builds `--prose-measure` of spec [Measures](../spec.md#measures) and the `KitDialog` width of
[Dialog widths](../spec.md#dialog-widths), delivering `engineering:prose-measure` and `engineering:dialog-widths`.

## Change

- `tokens.css` gains `--prose-measure`, and `KitProseBlock` and `KitMarkdown` cap themselves at it; the run delta's
  finding set and the routine's trend and last sweep keep their cap through the token, and every `max-width: 1200px`
  literal goes.
- `KitDialog` gains `width`; each of the ten stylesheets setting `--kit-dialog-width` (the cadence and routine panels,
  four gardening dialogs, four setup dialogs) gives way to the named width the spec maps it to, and the override is
  retired.
- A stylesheet this change leaves with no hue token or colour literal leaves `PALETTE_EXEMPT_FILES`, if the list still
  stands.

## Acceptance

- `KitDialog` sets its width class from `width` (`web:unit-test-scoped`).
- Its stories open at 560px, 640px, and 1120px for `narrow`, `form`, and `wide`, clamped on a phone, and ignore a
  `--kit-dialog-width` set from outside (`web:manual-workshop`).
- Each gardening and setup dialog opens at its named width, and long prose and the capped blocks in the gardening panes
  wrap at the measure, at `phone` and `desktop` (`web:manual-board`).
