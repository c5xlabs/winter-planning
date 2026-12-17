---
name: observation-guide
external: github:paul-gross/winter#830
depends-on:
  - linked-actions
---

# Demonstrate a GitLab-style observer and action together

Document [Interfaces](../spec.md#interfaces) and prove [Flows](../spec.md#flows) for `product:linked-cell-actions` and
`product:dashboard-contribution-outcomes` under `engineering:plugin-verification`.

## Change

- Add observer and private-target examples to the dashboard topic and extend the scratch check with a local two-worktree
  observer, a failing peer and an action that records a synthetic identifier instead of opening a URL.

## Acceptance

- `workspace:manual-dashboard`: capture the header and styled `!482` and `!517` cells, detail, clipping and `m` output.
  After a failed refresh there is no stale handoff. Verify responsive input and restored terminal.
- `workspace:unit-test` and `workspace:architecture`: topic and guidance checks pass with the new example.
