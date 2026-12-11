---
name: workspace-screen
external: github:paul-gross/winter#769
depends-on:
  - overview-collection
  - status-marks
  - history-screen
  - worktree-detail
  - standalone-detail
  - default-keys
---

# The workspace screen

Adds the screen the dashboard opens on: from [workspace-screen.md](../spec/workspace-screen.md), the Domain, Actions,
Keys on_key takes, Refresh and freshness, Drawing, The workspace table, The grid, Open, and Legend and services panel,
placing the marks of `status-marks`. Delivers the table, pinned, source-checkout, following, tmux, and legend bullets of
`product:dashboard-workspace-overview`; the refresh, countdown, stale, and newest-refresh bullets of
`product:dashboard-freshness`; the three-layout, automatic-layout label, and keyboard bullets of
`product:dashboard-layout-navigation`; and opening a detail of `product:dashboard-repository-detail`. The stale view,
the poll rule, and source-checkout marks in every layout are registered deviations under
`decision:workspace-dashboard/overview/reference-corrections`.

## Change

- `dashboard/workspace.rs` holds `WorkspaceScreen`, `ScreenKind::Workspace`, built from `Session.launch`, implementing
  `Screen`: `View` Loading until the first refresh ends, then Shown; refreshes at the first tick, every 30 s while none
  runs, and on r, under the root `dashboard refresh workspace`, through `collect::overview` with the last good
  configuration; captures of a configuration failure, each target failure, and a refresh failure, the configuration
  failure first, as the flow names and titles them.
- The drawing of Loading and Shown: header, labels, the workspace table at most 12 rows high, the grid in the active
  layout, the status bar with the legend, the stale mark at local time, and the refresh status, the services panel, and
  the footer's place.
- The grid in repos-as-rows, repos-as-columns, and list, each with every environment row and every loaded project entry,
  `PIN` on pinned names, the source-checkout mark after each project's name, and the layout label.
- `on_action` and `handles` for `workspace.refresh`, `workspace.open_log`, `app.quit`, `worktree.open_detail`,
  `workspace.jump_prev`, and `workspace.jump_next`; not for `workspace.open_agent_matrix`, so M does nothing and the
  footer omits it; `on_key` and `takes` for exactly the list per view and focus, Enter opening the detail of the focused
  table; `own_footer` empty.
- `structure.md`: the `dashboard/workspace` row extended with the modules the screen calls.

## Acceptance

`workspace:unit-test`: unit tests driving the screen through `Screen` with a `Work` inside a `thread::scope`,
`SessionFiles`, a scripted `RunPrograms`, a `MemoryHost` clock, and `TestBackend`:

- With the first refresh's configuration read held at the `SessionFiles` gate, the screen shows `Checking git status...`
  and a spinner frame; once the test releases the gate and the refresh ends, the tables show and the workspace table has
  focus.
- A refresh runs at the first tick and at 30 s and 60 s; a poll while one runs starts none; r while one runs starts one,
  and the older `Done` is dropped; the countdown restarts at each finished refresh.
- A configuration made malformed in `SessionFiles` mid-session keeps the last overview's repositories and captures
  `WorkspaceScreen.refresh(config)` titled `config error`; a failed worktree is captured as
  `WorkspaceScreen.refresh(<env>/<project>)`.
- A refresh failing outright while Shown keeps the overview and shows `stale since HH:MM:SS` in local time; on the first
  refresh it shows empty panels marked stale; a configuration failure of the same refresh is captured before the refresh
  failure.
- The workspace table shows Repositories, Branch (`—` when none, `?` magenta when unreadable), Status by the Cell rule,
  and Latest Commit dim.
- For two environments and three projects, one pinned, each layout shows both environments and all three projects with
  the pin and each source-checkout mark after the name; the list shows each worktree's upstream in Remote; with no
  environment the grid is empty; with Auto chosen the label reads `auto→<resolved layout>`.
- The legend explains every mark drawn, the tmux marks only where the provider is active; the services panel lists each
  environment with its badge, or `No worktrees`.
- `on_key`: Down at the table's last row focuses the grid; Up at the grid's row 0 focuses the table with its cursor
  unchanged; Tab and BackTab switch tables; PageUp, PageDown, Ctrl+Home, Ctrl+End, Home, and End act as the list gives;
  `x` answers `None`; `takes` is true for exactly the list of the present focus. Ctrl+K, through `workspace.jump_prev`,
  focuses the table and Ctrl+J, through `workspace.jump_next`, the grid; while Loading neither changes anything.
- Enter on a table row pushes `StandaloneDetail` of that row; on a grid cell, `WorktreeDetail` of its environment and
  repository with the launch tmux setup; on a repos-as-rows label cell (no environment), nothing; on a repos-as-columns
  environment label cell, `WorktreeDetail` of that environment with its first repository selected. L pushes the history
  screen; q quits; M changes nothing.
- With `DefaultKeys`, the footer is r Refresh, L Log, q Quit.
- `workspace:slice-gate` passes.

## Out of scope

- Cycling the layout, and t in the footer: `layout-cycle`.
- Handling `workspace.open_agent_matrix`, so M opens the agent view and shows in the footer:
  `epic:workspace-dashboard/agent-view`.
- The loop, the drawn footer, and notices: `dashboard-command`.
