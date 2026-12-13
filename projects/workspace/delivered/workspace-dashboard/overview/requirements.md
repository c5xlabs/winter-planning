# Workspace overview requirements

For `epic:workspace-dashboard/overview`.

## Compare workspace state (product:dashboard-workspace-overview)

An engineer can compare every feature environment's worktrees, the workspace's own repositories, and its standalone
repositories in one view, without losing the distinction between an environment, a repository, and that repository's
source checkout. The marks that differ from the reference tool follow
`decision:workspace-dashboard/overview/reference-corrections`.

Acceptance:

- The workspace itself, the product and harness repositories it holds, and each declared standalone appear in one table
  with their branch, commits ahead of and behind the branch each follows, uncommitted files, and latest commit.
- Each environment's worktrees show commits ahead of and behind main and uncommitted files. Where a worktree follows a
  branch other than main, its commits ahead of and behind that branch show too, and an upstream that is configured but
  not yet on the remote is marked when the worktree has commits to push.
- A clean worktree, a worktree with changes, and a repository the environment does not hold are each shown differently.
- A worktree, source checkout, standalone, or environment whose state cannot be read is marked as unreadable, never
  shown as clean, absent, or left out, and each such failure is kept in the session's failure history.
- Pinned repositories are marked in every layout.
- Each project's source checkout shows its uncommitted files and its commits ahead of and behind main beside the
  project's name in every layout; a clean, up-to-date checkout shows nothing there.
- Each environment shows the remote branch its worktrees follow and how many other distinct remote branches some of its
  worktrees follow, so an environment split across several branches is not shown as following one. An environment none
  of whose worktrees follows a branch says so.
- Where the workspace runs its services with tmux, each environment shows whether its tmux session is running or
  stopped. When the dashboard cannot tell, because tmux cannot be started, fails, or does not answer, it says so instead
  of showing the session as stopped.
- A legend on the overview explains the marks.

## Inspect the selected repository (product:dashboard-repository-detail)

An engineer can open the repository under the cursor and inspect the evidence behind its overview row.

Acceptance:

- Opening a worktree shows its environment with that repository selected; when the workspace's configuration no longer
  lists that repository, the environment's first repository is selected, and a worktree the environment does not hold
  stays selected and is shown as absent. Opening a repository from the workspace table shows that repository.
- The environment detail lists each worktree's branch and status, and shows the environment's tmux state and the branch
  its worktrees follow; moving among the worktrees updates the detail below.
- The detail shows the branch; whether the upstream is absent, configured but not yet on the remote, or present with the
  commits ahead and behind; the commits ahead of and behind main; the changed paths, the first 15 with a count of the
  rest; and a scrollable commit graph of the commits beyond main.
- The detail refreshes every 30 seconds and on demand, re-reading the repositories but not the configuration.
- When the detail cannot be read, the failure is kept in the session's failure history and the detail shown before stays
  in place, as in the reference tool.

## Lay out the overview to fit the workspace (product:dashboard-layout-navigation)

An engineer can view the workspace in the arrangement that suits its shape, move around it from the keyboard, and switch
arrangements without losing their place.

Acceptance:

- Repositories as rows, repositories as columns, and a list of one row per environment and repository show the same
  environments and repositories; the list shows each worktree's upstream on its own row.
- Automatic layout shows the list when the workspace has one project, repositories as rows when it has more projects
  than environments, and otherwise repositories as columns; while it is active, the overview names the layout it chose.
- Cycling goes automatic, columns, rows, list, and back, and keeps the selected environment and repository where they
  still exist, under `decision:workspace-dashboard/overview/reference-corrections`.
- The configured default can be inspected non-interactively; cycling during a session does not change it.
- The engineer moves between cells and tables, opens a detail and goes back, refreshes, cycles the layout, opens the
  failure history, and quits from the keyboard, and the footer shows the keys for the screen they are on.

## Trust refresh and freshness (product:dashboard-freshness)

An engineer can refresh manually or let the overview poll without restarting whenever repository state changes.

Acceptance:

- The overview refreshes on opening, every 30 seconds, and on demand, and shows a countdown that restarts after each
  refresh, or that a refresh is running.
- Repositories and environments added to or removed from the workspace's configuration appear or disappear on the next
  successful refresh, without a restart.
- When the configuration becomes malformed during a session, the overview keeps showing the last refresh read with a
  good configuration and records the failure in the session's failure history. When it is malformed at launch, the
  dashboard does not open and reports the configuration error, as the reference tool does.
- When a refresh fails outright, the overview keeps the last refresh it showed and marks it stale, under
  `decision:workspace-dashboard/overview/reference-corrections`.
- A slower older refresh cannot replace a newer accepted refresh or move details to the wrong selection, under
  `decision:workspace-dashboard/overview/reference-corrections`.
- The dashboard's documentation says which settings take effect on the next refresh and which need a restart, under
  `decision:workspace-dashboard/freshness-boundary`.

## Inspect session failures (product:dashboard-error-history)

An engineer can inspect a dashboard failure without rerunning the operation that caused it.

Acceptance:

- A session failure history lists, newest first and across screen changes, each failure's time, where it happened, the
  repository it concerned, its message, and, where there is one, the command, working directory, exit code, and error
  output.
- Repeated polling failures remain inspectable without producing a fresh intrusive notification every time: the same
  failing command notifies at most once every 30 seconds, and every occurrence is kept.
- Every failure is kept until the engineer clears the history, under
  `decision:workspace-dashboard/overview/error-retention`.
- The history does not outlast the dashboard and does not replace project-wide logging and tracing.
