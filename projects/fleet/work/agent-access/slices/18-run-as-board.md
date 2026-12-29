---
name: run-as-board
external: github:c5xlabs/winter-fleet#3144
depends-on:
  - run-as-chunks
  - run-as-cadences
code:
  - blizzard/web/projects/hub/src/app/board/new-hub-item/new-hub-item.ts::NewHubItem
  - blizzard/web/projects/hub/src/app/board/chunk-dock/chunk-detail.ts::ChunkDetail
  - blizzard/web/projects/hub/src/app/garden/cadences/cadence-form.ts::FleetCadenceForm
  - blizzard/web/projects/hub/src/app/garden/cadences/cadence-panel.ts::FleetCadencePanel
---

# Choose and see it on the board

Puts the choice where work is queued and cadences are written, and shows it on both details. Delivers the board's part
of `product:run-as-chosen`. Spec [Choosing and showing](../spec.md#choosing-and-showing).

## Change

- The new item, the routine run, and the cadence form offer what `GET /run-as-choices` answers, with builder chosen.
- The choice lists the steps of the chosen graph that act on the hub. With none there, or in any graph its edges lead
  to, the board says the choice changes nothing.
- A chunk's and a cadence's detail show what it runs as, and change it when `run_as_editable` allows.
- While `agent-access` is off the control and the line are absent.

## Acceptance

- The choices shown are the ones the hub answered, and left alone the board sends no choice (`web:unit-test-scoped`).
- The steps listed follow the edges into other graphs, and the sentence shows exactly when there are none
  (`web:unit-test-scoped`).
- A caller who may not edit sees the value and no control (`web:unit-test-scoped`, `web:story-render`).
- On a running hub, a person changes what a cadence runs as from its detail, and reads the new value after a reload
  (`web:manual-board`).
