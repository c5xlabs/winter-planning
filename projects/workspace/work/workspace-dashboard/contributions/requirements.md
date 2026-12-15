# Dashboard contributions requirements

For `epic:workspace-dashboard/contributions`.

## Add status where engineers compare work (product:dashboard-contribution-outcomes)

An engineer can compare plugin observations alongside Winter's own status in the same table. The
[review example](../presentations/review.md) shows the GitLab plugin on two branches of the same repository.

Acceptance:

- A plugin can add several separately styled pieces of text to one cell, such as `!482 ✔ ✗`. The number, approval and
  pipeline result remain distinguishable without colour, even on a clean worktree.
- Environment observations appear beside the environment name. Changing layout or entering detail keeps the observations
  with the right environment and worktree. An absent worktree never inherits another's marks.
- The engineer can identify each source when several plugins contribute. On a narrow screen they can read the native
  status and tell when more information is available in detail.
- A failed lookup is distinguishable from no matching request. Navigation, native status and other plugins remain
  usable.

## Act on the displayed item (product:linked-cell-actions)

An engineer can use a shortcut from `epic:workspace-dashboard/actions` to open the item shown by that plugin.

Acceptance:

- With `!482` and `!517` on adjacent worktrees, `m` on `!482` opens that request without another search.
- Moving focus, switching branches or refreshing cannot redirect the action to a different request. If the displayed
  item is no longer current, the engineer learns why the action is unavailable.
- A missing or failed observation leaves no old target behind. A plugin's private link never appears as cell text.
