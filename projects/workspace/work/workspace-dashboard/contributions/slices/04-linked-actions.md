---
name: linked-actions
external: github:paul-gross/winter#829
depends-on:
  - detail-observers
code:
  - winter-workspace/crates/core/src/dashboard.rs::Dashboard::press
  - winter-workspace/crates/core/src/dashboard.rs::Dashboard::fire_due
  - winter-workspace/crates/core/src/dashboard/work.rs::Work
---

# Bind an action to the observation the operator saw

Implement the `requires` branch of [Interfaces](../spec.md#interfaces) and [Flows](../spec.md#flows) for
`product:linked-cell-actions` under `engineering:dashboard-data-authority`.

## Change

- Enable a dependent action only for its own valid observer and matching scope. Bind the target and displayed spans
  together. Record which observations were fully shown after presenting a frame and use that record to issue a revocable
  permission for one invocation.
- Revalidate at dispatch, including held sequences. Refuse stale or missing targets without another lookup. Keep private
  data out of rendering, history, logs and traces.

## Acceptance

- `workspace:unit-test`: two adjacent MRs, two owners, both screens and an environment action reach only their own
  targets. Invalid dependencies and empty results launch nothing.
- `workspace:unit-test`: put branch change, refresh and invalidation on each side of the dispatch boundary. The action
  is refused or receives the captured value once, never the replacement. Inspect recorded output for leaks.
- `workspace:unit-test`: accept a reply before redraw and fire a due key; the unseen target cannot launch. Clip the
  observation in the overview; dispatch stays unavailable until a frame shows its full text for the selected subject.
- `workspace:manual-dashboard`: use a local action that records synthetic targets. Invoke it on adjacent worktrees, then
  repeat with the selected observation clipped or stale and verify no new target is recorded.
