---
name: reports-on-the-board
external: github:c5xlabs/winter-fleet#3202
depends-on:
  - sentinels-page
code:
  - blizzard/web/projects/hub/src/app/garden/proposals/proposal-panel.ts::FleetProposalPanel
  - blizzard/web/projects/hub/src/app/core/auth/nav-access.model.ts::navAccess
---

# Read reports on the board

Adds the feed of reports, and shows each on what it is about. Delivers the board half of `product:operator-reports`.
Spec [surfaces.md](../spec/surfaces.md#board-and-runner-page); [mockup](../mockups/hub-reports.html). Absent while the
flag is off.

## Change

- `sentinels/reports` lists reports newest first, narrowed by sentinel or project, each leading to its conversation.
- A chunk's page and a proposal's show the reports about them.

## Acceptance

- The feed pages, narrows, and gains a report when its frame arrives (`web:unit-test-scoped`).
- A proposal left open shows the reason reported (`web:unit-test-scoped`).
- The feed, an empty feed, and both panels have stories (`web:story-render`).
