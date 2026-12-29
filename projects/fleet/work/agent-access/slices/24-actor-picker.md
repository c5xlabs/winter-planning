---
name: actor-picker
external: github:c5xlabs/winter-fleet#3153
depends-on:
  - events-by-actor
code:
  - blizzard/web/projects/hub/src/app/events/events-page.ts::EventsPage
  - blizzard/web/projects/hub/src/app/events/events.query.ts::injectHubEventsQuery
---

# Pick an actor on the board's events page

Puts the filter on the board's events page. Delivers the board's part of `product:attributed-acts`. Spec
[What agents did](../spec.md#what-agents-did).

## Change

- The events page has a picker filled from `GET /api/events/actors`, and keeps the choice in the page's address beside
  its other filters.
- An act's row shows the agent, the identity, the work, and the person, and links to the chunk.
- With nothing picked the page is what it is today.

## Acceptance

- Picking an actor reads the filtered feed, clearing it reads the whole one, and a shared address opens with the same
  choice (`web:unit-test-scoped`).
- The picker and an act's row render with and without an identity, and the picker is absent when there are no actors
  (`web:story-render`).
- On a running hub, an operator picks an identity and reads what it changed, in order (`web:manual-board`).
