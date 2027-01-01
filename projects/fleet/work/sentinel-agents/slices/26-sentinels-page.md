---
name: sentinels-page
external: github:c5xlabs/winter-fleet#3202
depends-on:
  - sentinel-event-frames
  - link-acts-to-turns
code:
  - blizzard/web/projects/hub/src/app/shell/app.routes.ts::VIEW_ROUTES
  - blizzard/web/projects/hub/src/app/shell/nav/navigation.model.ts::SIDEBAR_ENTRIES
  - blizzard/web/projects/fleet/src/lib/transcripts/transcript-viewer.ts::TranscriptViewer
---

# The sentinels page

Adds the board's page for the tenant's sentinels and the one opened. Delivers the board half of
`product:manage-sentinels` and the live view in `product:every-turn-recorded`. Spec
[surfaces.md](../spec/surfaces.md#board-and-runner-page); [mockup](../mockups/hub.html). Absent while the flag is off.

## Change

- Lists each sentinel with its state, last wake, and queue, per project for a project sentinel, and says why one waits.
- Opening one shows its spending, notes, and conversations turn by turn, with what woke each, what it changed, where it
  rotated or compacted, and where it was cut short.
- An operator pauses, resumes, wakes, and removes it there, looks at an event again, and corrects its notes.

## Acceptance

- Each state, waiting reason, and end cause has a story (`web:story-render`).
- New turns appear as `sentinel-turns` frames arrive (`web:unit-test-scoped`).
- A correction that meets a newer revision shows both texts and loses neither (`web:unit-test-scoped`).
- Without `sentinel:edit` no act is offered, and with the flag off there is no nav entry and the route is guarded
  (`web:unit-test-scoped`).
- From an act, the operator lands on the turn that made it (`web:unit-test-scoped`, `web:manual-board`).
