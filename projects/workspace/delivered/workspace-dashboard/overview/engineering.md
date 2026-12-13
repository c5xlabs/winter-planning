# Workspace overview engineering requirements

For `epic:workspace-dashboard/overview`.

## What already holds

- `epic:parallel-workspaces/coordinated-git` owns the per-worktree probe and the `dashboard` block of
  `ws status --json`, whose layout resolution the overview shares rather than recomputes.
- `epic:parallel-workspaces/workspace-configuration` reads `[tui.dashboard]` and `[keybindings]`, refusing an unknown
  layout at load.
- `engineering:bounded-fan-out` bounds the overview's probes as it bounds `ws status`.

## Tolerant overview collection (engineering:dashboard-tolerant-collection)

An overview refresh never ends at the first failing probe, as `ws status` does: a worktree, source checkout, standalone,
environment, or tmux probe that fails marks only its own target and records one failure naming it, and every other probe
of the refresh still runs and is shown. Serves `product:dashboard-workspace-overview` and `product:dashboard-freshness`.

Acceptance:

- A refresh of three environments in which one worktree's git call fails shows every other worktree's state, marks that
  worktree unreadable, and records exactly one failure naming it.

## Local error evidence (engineering:dashboard-error-accounting)

Captured errors preserve structured causes and target attribution independently of notification deduplication;
deduplication cannot suppress the retained occurrence. Retention and truncation follow
`decision:workspace-dashboard/overview/error-retention`, and clear removes both visible history and its
notification-suppression state without affecting operation state. Serves `product:dashboard-error-history`.
