---
name: overview-observers
external: github:paul-gross/winter#827
depends-on:
  - observation-batches
  - epic:workspace-dashboard/overview
  - epic:agent-ready-operation/executable-extensions
code:
  - winter-workspace/crates/core/src/dashboard/workspace.rs::WorkspaceScreen
  - winter-workspace/crates/core/src/dashboard/workspace.rs::grid_data
  - winter-workspace/crates/core/src/dashboard/work.rs::Work
---

# Refresh and draw attributed overview observations

Connect the overview to [Flows](../spec.md#flows) for `product:dashboard-contribution-outcomes`,
`engineering:contribution-failure-isolation` and `engineering:dashboard-work-lifecycle`.

## Change

- Schedule enabled observers on accepted snapshots through the shared read scheduler. Revoke prior generations at
  refresh start and on hide. Keep one series per observer and advance it one chunk at a time, including after a failed
  chunk. Keep results by logical identity, independent of cursor or layout.
- Append attributed, styled spans to cells and headers in each layout, preserving native status and indicating clipping.
  Keep required actions unavailable until dispatch can validate their targets.

## Acceptance

- `workspace:unit-test`: scripted refreshes and buffer checks cover clean, changed and absent worktrees, header
  ownership, narrow layouts, two plugins, control text and layout cycling with no repeated observations.
- `workspace:unit-test`: a stalled batch, failed native refresh and late old generation cannot block navigation, revive
  actionable state or erase another owner's marks. Empty, pending and failed look different.
- `workspace:unit-test`: drive the real scheduler with scripted child outcomes across multiple chunks. Fail a middle
  chunk and observe results from both its neighbours. Refresh with a chunk running and more queued in its series;
  discard the late reply and remaining old chunks while the new series and another observer still publish.
- `workspace:manual-dashboard`: use local stand-in observers to check attributed cells and headers across layouts and
  terminal sizes. Fail one observer on refresh and verify its mark changes while native status and navigation still
  work.
