---
name: detail-observers
external: github:paul-gross/winter#828
depends-on:
  - overview-observers
code:
  - winter-workspace/crates/core/src/dashboard/detail.rs::WorktreeDetail
  - winter-workspace/crates/core/src/dashboard/detail.rs::WorktreeDetail::draw_table
---

# Carry observations into worktree detail

Apply [Flows](../spec.md#flows) to detail for `product:dashboard-contribution-outcomes` under
`decision:workspace-dashboard/freshness-boundary` and `engineering:dashboard-observation-consistency`.

## Change

- Reuse the observation lifecycle with the detail screen's own environment snapshot and generation. Present the
  environment header, a separate contributions column and readable full text for the selected row.
- Cancel outstanding reads on hide or close. Reload on return; never transplant overview results by row number.

## Acceptance

- `workspace:unit-test`: a scripted drilldown with reordered repositories and a clipped overview shows the full right
  owner's text without replacing Git status. Cursor movement alone never repeats a batch.
- `workspace:unit-test`: hide, return and pop during pending work. Old completions cannot decorate a new detail instance
  or restore a failed target.
- `workspace:manual-dashboard`: from a clipped scratch overview, enter worktree detail and verify the full observation
  stays with the right row. Leave during a delayed read, then return and verify that a late reply does not revive it.
