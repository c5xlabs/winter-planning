---
name: layout-primitives
external: github:paul-gross/blizzard#2921
depends-on:
  - role-tokens
  - panel-inset
code:
  - blizzard/web/projects/hub/src/app/garden/routines/routine-panel.ts::FleetRoutinePanel
  - blizzard/web/projects/hub/src/app/garden/cadences/cadence-panel.ts::FleetCadencePanel
  - blizzard/web/projects/hub/src/app/garden/runs/run-delta.ts::FleetRunDelta
  - blizzard/web/projects/hub/src/app/runners/runner-view.ts::RunnerPanelView
  - blizzard/web/projects/hub/src/app/runners/served-project-group.ts::ServedProjectGroup
  - blizzard/web/projects/hub/src/app/settings/hub-settings/hub-setting-field.ts::HubSettingField
  - blizzard/web/projects/fleet/src/lib/chunk/chunk-page/chunk-general-tab.ts::ChunkGeneralTab
---

# Panel stack, divided list, and dot join

Builds the parts of spec [Layout parts](../spec.md#layout-parts) on the gap and join tokens of
[Measures](../spec.md#measures), delivering `engineering:panel-stack`, `engineering:divided-list`, and
`engineering:dot-join`; follows `decision:ui-design-language/kit-carries-shapes`.

## Change

- `tokens.css` gains `--stack-gap` and `--join-gap`.
- The kit gains `fleet-kit-panel-stack`, `fleet-kit-divided-list`, and `fleet-kit-dot-join` with its `parts` input, each
  with stories.
- Every detail pane's hand-typed panel column takes the panel stack (the routine and cadence panes, the chunk page's
  general tab); every adjacent-sibling border takes the divided list (the cadence chores, the runner view's host groups,
  the routine's recent runs, the hub settings' fields); the run delta's entry heads and the fleet's binding lines take
  the dot join.
- Record headers are left alone; `record-head` converts them.
- A stylesheet this change leaves with no hue token or colour literal leaves `PALETTE_EXEMPT_FILES`, if the list still
  stands.

## Acceptance

- The divided list renders a `<ul>` of `<li>`s and nothing when empty; the dot join puts an aria-hidden dot after every
  part but the last, from projected parts or from `parts` (`web:unit-test-scoped`).
- The stack's gap, the list's one hairline between items, and a dot join narrowed until it wraps never starting a line
  with a dot show in their stories (`web:manual-workshop`).
- Each new part's stories render (`web:story-render`).
- The converted screens show one gap and one separator style, the page column the only scroller, at `phone` and
  `desktop` (`web:manual-board`), and the runner app's chunk page the same (`web:manual-panel`).
