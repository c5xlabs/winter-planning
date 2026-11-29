# Workspace overview requirements

For `epic:workspace-dashboard/overview`.

## Compare workspace state (product:dashboard-workspace-overview)

An engineer can compare project worktrees and standalone repositories without losing the distinction between an
environment, a repository, and its source checkout.

Acceptance:

- The overview identifies environments, worktrees, standalone repositories, pinned repositories, dirtiness, and
  divergence from main and from the configured upstream where available.
- No upstream, a configured upstream that has not appeared remotely, and an existing upstream are distinguishable.
- Source-checkout dirtiness/divergence and per-worktree remote differences remain visible; an environment with several
  distinct remote branches is not presented as uniformly connected to just one.
- Available environment service observations are distinguishable from native repository status; missing or failed
  observations are not rendered as healthy stopped or clean state.

## Inspect the selected repository (product:dashboard-repository-detail)

An engineer can open the repository under the cursor and inspect the evidence behind its overview row.

Acceptance:

- Opening a worktree retains the chosen repository within its environment; opening a standalone shows that repository.
- Details show branch, upstream condition, divergence, changed paths, and navigable commit topology where present.
- Moving among repositories updates the detail; removed or unavailable selections have an explicit fallback or error
  rather than silently displaying another repository's old details.
- One failing part of the detail view does not blank the rest of it.

## Lay out the overview to fit the workspace (product:dashboard-layout-navigation)

An engineer can view the workspace in the arrangement that suits its shape and switch arrangements without losing their
place.

Acceptance:

- Row-oriented, column-oriented, and list views show the same selected environment/repository relation; automatic layout
  follows workspace shape, and cycling layout preserves the logical selection where it still exists.
- When automatic layout is active, the overview shows which layout it resolved to.
- A configured default can be inspected non-interactively; session-only layout changes do not rewrite that default.

## Trust refresh and freshness (product:dashboard-freshness)

An engineer can refresh manually or let the overview poll without restarting whenever repository state changes.

Acceptance:

- The overview refreshes on opening, every 30 seconds, and on demand, and shows the time until the next refresh or that
  one is running.
- Repository/environment additions and removals become visible on a successful overview refresh of the effective
  workspace declarations, not only after restarting.
- A malformed configuration during a session preserves usable last-good observations, identifies the refresh failure,
  and does not imply that stale state is current; initial failure shows an error rather than an endless loading view.
- A slower older refresh cannot replace a newer accepted refresh or move details to the wrong selection.
- The dashboard explains which settings are live and which require reopening a view or restarting, as settled by
  `decision:workspace-dashboard/freshness-boundary`.

## Inspect session failures (product:dashboard-error-history)

An engineer can inspect a dashboard failure without rerunning the operation that caused it.

Acceptance:

- A session-local view retains captured operation time, location, target, message, and available command/cwd/exit/error
  details across screen navigation, including configuration and contribution failures.
- Repeated polling failures remain inspectable without producing a fresh intrusive notification every time.
- The engineer can clear the retained history; retention limits or truncation are visible under
  `decision:workspace-dashboard/overview/error-retention` rather than silently losing evidence.
- The view does not promise persistence after dashboard exit or replace project-wide logging and tracing.
