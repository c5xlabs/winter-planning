---
name: selection-context
external: github:paul-gross/winter#819
depends-on:
  - source-registry
code:
  - winter-workspace/crates/core/src/dashboard/collect.rs::overview
  - winter-workspace/crates/core/src/dashboard/collect.rs::environment
  - winter-workspace/crates/core/src/dashboard/workspace.rs::WorkspaceScreen
  - winter-workspace/crates/core/src/dashboard/detail.rs::TableTarget
---

# Resolve a selection by identity

Build [Domain](../spec.md#domain) and the focus rules in [Interfaces](../spec.md#interfaces) for
`product:selection-actions` under `engineering:dashboard-observation-consistency` and `engineering:bounded-fan-out`.

## Change

- Derive the applicable scopes from the active screen, layout and focus. Collect branch, upstream and revision once per
  snapshot and project the selected repository and ordered environment members.
- Provide the pre-launch identity check. Distinguish missing worktrees, unreadable state and valid nulls. Never use
  lossy paths, an implicit repository as a standalone, or a row number as identity.

## Acceptance

- `workspace:unit-test`: map the same worktree in all layouts and both detail types; exercise labels, a missing
  worktree, root and standalone rows, and the most-specific match for a multi-scope action.
- `workspace:component-test`: fixture repositories cover detached and unborn heads, a changed upstream and a removed
  sibling. Refuse a changed selection or incomplete inventory instead of returning another checkout.
