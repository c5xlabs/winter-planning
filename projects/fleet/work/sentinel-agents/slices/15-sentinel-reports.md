---
name: sentinel-reports
external: github:c5xlabs/winter-fleet#3197
depends-on:
  - sentinel-credential
code:
  - blizzard/src/winter_fleet/wire/chunk.py::ChunkDetail
  - blizzard/src/winter_fleet/wire/garden_proposal.py::GardenProposalView
---

# Reports for the operator

Lets a sentinel send a report, and an operator read every report in one feed. Delivers the hub half of
`product:operator-reports`; shaped by `decision:sentinel-agents/reports-apart`. Spec
[surfaces.md](../spec/surfaces.md#http). Behind the flag.

## Change

- Adds `sentinel_reports`, `POST /reports` for a sentinel's own credential alone, and `GET /reports` with its filters.
- A report has the area of the conversation it came from.
- A chunk's detail and a proposal's gain `reports`.

## Acceptance

- A report about a proposal is in the feed and on the proposal, and names its conversation
  (`blizzard:component-test-scoped`).
- Nothing but a report appears in the feed (`blizzard:component-test-scoped`).
- The feed narrows to one sentinel and to one project, and a member granted only `winter` sees none about `blizzard`
  (`blizzard:component-test-scoped`).
- A person posting one is refused, and so is one over 8 KiB (`blizzard:component-test-scoped`).
