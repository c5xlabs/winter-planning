---
name: board-work-person
external: github:c5xlabs/winter-fleet#3126
depends-on:
  - chunk-acts
  - accountable-views
  - awaiting-person
code:
  - blizzard/web/projects/hub/src/app/board/chunk-dock/chunk-detail-panel.ts::ChunkDetailPanel
  - blizzard/web/projects/hub/src/app/garden/cadences/gardening-cadence-detail.ts::GardeningCadenceDetail
---

# The board shows whose work it is

Shows a chunk's person, who had it before, and who did what to it. It delivers the board half of
`product:accountable-user` and `product:acts-by-person` from the detail row of [surfaces.md](../spec/surfaces.md)
§Board.

## Change

- Chunk detail shows the person, the history, the acts, and, for a waiting chunk, whose departure it waits on. Cadence
  detail shows the person and the same wait.
- No card, row, or list shows who work answers to.

## Acceptance

- The detail shows the admin who promoted a contributor's chunk, both in its history, who paused and who resumed it, and
  whom a waiting chunk or cadence answers to. Verify with `web:unit-test-scoped` and `web:story-render`.
- The history and acts scroll inside the dock at desktop and phone widths. Verify with `web:shell-sweep`.
- No board card names a person. Verify with `blizzard:ui-scoped`.
