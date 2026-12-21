---
name: record-head
external: github:paul-gross/blizzard#2922
depends-on:
  - layout-primitives
  - ref-and-link
code:
  - blizzard/web/projects/hub/src/app/garden/routines/routine-panel.ts::FleetRoutinePanel
  - blizzard/web/projects/hub/src/app/garden/cadences/cadence-panel.ts::FleetCadencePanel
  - blizzard/web/projects/hub/src/app/garden/scopes/scope-panel.ts::FleetScopePanel
  - blizzard/web/projects/hub/src/app/garden/findings/finding-panel.ts::FleetFindingPanel
  - blizzard/web/projects/hub/src/app/garden/proposals/proposal-panel.ts::FleetProposalPanel
  - blizzard/web/projects/hub/src/app/garden/runs/run-delta.ts::FleetRunDelta
---

# Kit record header

Builds `KitRecordHead` per spec [Record header](../spec.md#record-header), delivering `engineering:record-head`, on the
dot join and its `parts` input from `layout-primitives` and the ref from `ref-and-link`.

## Change

- The kit gains the record header: a lead slot, the name as a heading in `--c-name` or, with `nameRole` `ref`, as a ref,
  dot-joined meta parts after it, and trailing actions in `KitButton`'s default size that wrap onto their own row below
  a 560px inline size, over a hairline the width of the head, with stories.
- The routine, cadence, scope, finding, proposal, and run detail panes take it, and their own header rows, `*-actions`
  rows, and dot rules are deleted.
- A stylesheet this change leaves with no hue token or colour literal leaves `PALETTE_EXEMPT_FILES`, if the list still
  stands.

## Acceptance

- The head renders its name at the requested heading level, a dot between the name and each meta part, and its actions
  after them (`web:unit-test-scoped`).
- Its stories render with and without a lead, meta parts, and actions (`web:story-render`), and at 559px and 560px of
  inline size the actions wrap and do not (`web:manual-workshop`).
- The six detail panes' headers match one another at `phone` and `desktop` (`web:manual-board`).

## Out of scope

- The chunk detail, chunk page, and drawer headers, which are another shape.
