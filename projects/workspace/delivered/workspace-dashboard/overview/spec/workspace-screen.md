# Workspace screen

The screen the dashboard opens on: its loading view, the workspace table, the feature grid in three layouts, the legend,
the refresh status, the services panel, its keys, and the dashboard's topic. What a refresh reads is
[collection.md](./collection.md); the event loop, `Screen`, `Work`, `Session.launch`, `DefaultKeys`, and `safe` are
[runtime.md](./runtime.md); the screens it opens are [detail-screens.md](./detail-screens.md) and
[error-history.md](./error-history.md), and the agent view, `epic:workspace-dashboard/agent-view`'s. Key bindings are
`DefaultKeys` until `epic:workspace-dashboard/keymap` replaces them. Reference locations are paths under
`tools/winter-cli/src/winter_cli/` of the `winter-dev` repository at `6c2eca0`; "WS" is
`modules/tui/screens/workspace/`, "W" `modules/tui/widgets/`, "CSS" `modules/tui/styles/app.tcss`.

## Domain

```rust
// crates/core/src/dashboard/workspace.rs — product:dashboard-workspace-overview, product:dashboard-freshness,
// product:dashboard-layout-navigation
pub(crate) struct WorkspaceScreen {
    id: u64,
    view: View,
    last_good: Arc<Workspace>,             // the configuration of the newest accepted refresh; Session.launch first
    launch: Arc<Workspace>,                // Session.launch, cloned when the screen is built: what the details read
    launch_tmux: Option<Option<TmuxSetup>>, // Overview.tmux of the first accepted refresh: the worktree detail's
    chosen: DashboardLayout,               // launch's [tui.dashboard] layout, then each cycle's; never written back
    focus: Focus,
    table_cursor: usize,                   // row of the workspace table
    grid_cursor: (usize, usize),           // (row, column) of the grid, in the active layout
    poll: Poll,
}
enum View {
    Loading,                               // before the first refresh ends
    Shown { overview: Overview, stale: Option<OffsetDateTime> },   // stale: when the newest refresh failed outright,
}                                                                  // local time (Clock::now_local)
enum Focus { Table, Grid }                 // the table first, as the focus chain orders them
struct Poll { next: Duration, running_since: Option<Duration>, finished_at: Duration }  // detail screens share it
/// The layout drawn: chosen, with Auto read as Overview.auto.
fn active(chosen: DashboardLayout, overview: &Overview) -> DashboardLayout;
/// (env, repo) under the grid cursor in the active layout; None on a label cell.
fn selection(&self) -> (Option<&str>, Option<&str>);

pub(crate) const POLL: Duration = Duration::from_secs(30);       // WS/screen.py:115
const SPINNER: [char; 10] = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏'];   // W/refresh_status.py:7
const PIN: &str = "\u{1F4CC}\u{FE0E} ";  // text-style pushpin; an unpinned name is padded with three spaces
                                         // WS/feature_worktrees.py:16-22
```

### Actions

```text
# DefaultKeys for ScreenKind::Workspace, each a native binding (runtime.md, Key dispatch); reference:
# modules/tui/keybindings/actions.py:61-72
id                            key     footer           effect
workspace.refresh             r       Refresh          start a refresh now, superseding one that runs (Refresh)
workspace.open_log            L       Log              push the history screen (error-history.md)
workspace.cycle_layout        t       Cycle layout     Layout cycle
workspace.open_agent_matrix   M       Agent matrix     push the agent view (epic:workspace-dashboard/agent-view)
app.quit                      q       Quit             Transition::Quit
worktree.open_detail          enter   (hidden)         Open
workspace.jump_prev           ^k      (hidden)         focus := Table, once the tables are shown
workspace.jump_next           ^j      (hidden)         focus := Grid, once the tables are shown
footer: own_footer is empty; the natives follow it (runtime.md, Key dispatch, footer)
```

### Keys on_key takes

```text
# reference: Textual 8.2.4 screen.py:270-273 (Screen BINDINGS), widgets/_data_table.py:273-284 (DataTable BINDINGS),
# WS/standalone_repos.py:14-39 and WS/feature_worktrees.py:26-67 (the tables' h, j, k, l and their overrides).
# The one list of the keys the workspace screen takes before a native; takes(key) is true exactly for these, in the
# present view and focus. Every other key -> None. Each answers Some(Stay) unless it says otherwise
any view            Tab, BackTab          Loading: nothing; Shown: focus := the other table
Shown, focus Table  Enter                 Open (below): Some(Push) or Some(Stay)
                    Up, k                 cursor up one row, stopping at row 0
                    Down, j               cursor down one row; at the last row, an empty table included, focus := Grid
                    Left, h, Right, l     scroll the table one column of cells left or right (a row cursor)
                    PageUp, PageDown      cursor up or down by the table's visible height in rows, clamped
                    Ctrl+Home, Ctrl+End   cursor to the first or last row
                    Home, End             scroll the table fully left or right
Shown, focus Grid   Enter                 Open (below)
                    Up, k                 cursor up one row; at row 0, focus := Table, the table's cursor unchanged
                    Down, j, Left, h,     cursor one row down, one column left or right, stopping at the grid's edges;
                    Right, l              the cursor may sit on a label column
                    PageUp, PageDown      cursor up or down by the grid's visible height in rows, clamped
                    Ctrl+Home, Ctrl+End   cursor to the first or last row, same column
                    Home, End             cursor to the first or last column, same row
the focused table draws its cursor highlighted; the other draws none; a cursor moved out of view scrolls it in
```

## Interfaces

### Refresh and freshness

```text
# reference: WS/screen.py:104-115,136-199,209-247, W/refresh_status.py; product:dashboard-freshness,
# engineering:dashboard-work-lifecycle, runtime.md (Work: polls, cancelled, accepts)
first on_tick       start a refresh; poll.next := now + POLL
on_tick             now >= poll.next -> poll.next += POLL until it is after now: every 30 s from the screen's start,
                    as the reference's interval; then start a refresh unless work.running(id, Refresh): a poll
                    never supersedes the refresh that runs
r                   start a refresh whether or not one runs; the poll schedule is unchanged
start               work.start(id, Refresh, REFRESH_WORKSPACE, task), the root name session-tracing.md's;
                    poll.running_since := now; a start while one runs sets the older one's cancel flag, and its Done
                    is dropped (runtime.md, Work); task: collect::overview(ports, last_good.clone())
on_done Ok(o)       o.config_failure Some(e) -> capture { "WorkspaceScreen.refresh(config)", None, Config(e),
                    "config error" }; each o.failures entry f -> capture { "WorkspaceScreen.refresh(<f.target>)",
                    f.repository, f.cause, f.cause.title() }
                    last_good := o.workspace; launch_tmux None -> launch_tmux := Some(o.tmux.clone())
                    view := Shown { o, stale: None }; cursors kept as (row, column), clamped to the new tables, as
                    the reference keeps the cursor coordinate (WS/feature_worktrees.py:114-122); the first Shown
                    focuses Table
on_done Err(f)      f.config_failure Some(e) -> capture it first, as Ok does; then capture { "WorkspaceScreen.refresh",
                    None, f.cause, f.cause.title() }, as the reference captures the config error in its reload
                    before the refresh error (DSS:116-122, WS/screen.py:159-181); view Shown -> stale :=
                    Some(clock.now_local()), the overview kept; Loading -> view := Shown { the overview of last_good
                    with no table row, project, or environment and tmux None, stale: Some(clock.now_local()) }: the
                    empty panels the reference shows (WS/screen.py:172-176)
every on_done       poll.running_since := None; poll.finished_at := now
added or removed    a project entry, a standalone, or an environment directory: in or out at the next accepted
                    refresh, as every refresh reloads the configuration (collection.md, Configuration)
```

Registered deviation, `decision:workspace-dashboard/overview/reference-corrections`: the poll starts no refresh while
one runs, and r still starts one at once, replacing it; the reference's 30 s interval starts a refresh whether or not
one is in flight (WS/screen.py:115, `set_interval`; DSS:54-57).

Registered deviation, `decision:workspace-dashboard/overview/reference-corrections`: a refresh that fails outright keeps
the last overview, marked stale; the reference blanks every panel (WS/screen.py:172-181). An older refresh never
replaces a newer accepted one (runtime.md, Work).

### Drawing

```text
# reference: WS/screen.py:80-110,213-252, CSS:1-75; every repository string through safe
Loading             session.title header; centered "Checking git status..." and below it the spinner frame
                    SPINNER[(now - running_since) / 100 ms % 10]; the footer. Nothing else is drawn; a
                    configuration malformed at launch never reaches it (runtime.md, The session, step 3)
Shown, top to bottom
  header            session.title
  label             "Standalone Repositories" bold, centered, one blank line above and below
  workspace table   at most 12 rows high, scrolled to its cursor (The workspace table)
  label             "Feature Repositories — <layout label>" bold, centered, two blank lines above, one below
  grid              the remaining height (The grid)
  status bar        legend, centered, then at the right: "stale since HH:MM:SS " yellow bold when stale (local),
                    then the refresh status
  services panel    at most 6 rows, a rule above it (Services panel)
  footer
refresh status      running_since Some(t): SPINNER[(now - t) / 100 ms % 10] cyan, " refreshing…" dim
                    otherwise "<n>s" dim, n = 30 - whole seconds since finished_at, at least 0: the countdown
                    restarts at each finished refresh, accepted or failed (W/refresh_status.py:17-44)
layout label        chosen Auto: "auto→<Overview.auto>"; otherwise the chosen layout; each spelled as the
                    configuration spells it: "repos-as-rows", "repos-as-columns", "list" (WS/feature_worktrees.py:74-79)
```

### The workspace table

```text
# reference: WS/standalone_repos.py:50-115; product:dashboard-workspace-overview
row cursor; columns "Repositories" (40 wide) | "Branch" (20) | "Status" (20) | "Latest Commit"
one row per Overview.table entry, in order
  Repositories   the name
  Branch         CheckoutRead.branch, "—" when None; "—" for Absent; "?" magenta for Unreadable
  Status         Read::Ok: Cell rule's parts for ahead, behind, dirty, joined by one space; none -> "·" dim
                 Read::Absent: "-"; Read::Unreadable: "?" magenta
  Latest Commit  latest_commit dim, "—" when None or not Read::Ok
```

### Cells

```text
# reference: WS/repo_status.py:8-63; one rule for every worktree cell, source-checkout mark, and detail Status cell
Read::Ok(p), r = p.row, main_ref = "origin/<r.main_branch>" or none when main_branch is empty
  parts           "+<ahead>" green when ahead > 0; "-<behind>" yellow when behind > 0; "1 file" or "<n> files" red
                  when dirty > 0; joined by one space
  differs         r.upstream is Some(u) and u != main_ref
  divergence      differs and (tracking_ahead > 0 or tracking_behind > 0)
  unpushed        differs and not tracking_ref_present and ahead > 0
  none of these   "·" dim                                     # clean
  else            parts, then when divergence " [+a, -b]" cyan, each term only when non-zero; else when unpushed
                  " [+]" dark orange (indexed colour 208); the leading space only after parts
Read::Absent      "-"                                         # a repository the environment does not hold
Read::Unreadable  "?" magenta                                 # the probe failed: never clean, absent, or left out
colours           green, yellow, red, cyan, magenta are the terminal's named colours; dim is the DIM modifier
```

### Source-checkout marks

```text
# reference: WS/feature_worktrees.py:252-258, modules/workspace/env_status_service.py:162-167;
# product:dashboard-workspace-overview
mark(project)     Read::Ok(p) with ahead, behind, or dirty non-zero: " " + the Cell rule of p; Read::Unreadable:
                  " ?" magenta; otherwise nothing: a clean, up-to-date, or absent checkout shows nothing
it follows the project's name in every layout: the row label of repos-as-rows, the column header of
repos-as-columns, and the Project cell of list
```

Registered deviation, `decision:workspace-dashboard/overview/reference-corrections`: the reference shows the mark with
repositories as rows only (WS/feature_worktrees.py:281-288).

### The grid

```text
# reference: WS/feature_worktrees.py:87-250; product:dashboard-layout-navigation
no environment    the grid is empty: no column and no row, in every layout (WS/feature_worktrees.py:100-106)
name(project)     PIN when pinned, else three spaces; then the name; then mark(project)
env title         the name with its first character upper-cased and the rest lower-cased, then " " and the tmux
                  badge when there is one; padded to 12
tmux badge        Running "●", Stopped "○", Unknown "?"; none when Environment.tmux is None
branch label      Read: following.branch, then "+<others>" when others > 0; "—" when branch is None
                  Unreadable: "?"
cell(env, p)      the env's cell for p by the Cell rule; every cell of an Unreadable environment is "?" magenta
repos-as-rows     cell cursor; column 0 "Repositories" (40 wide), then one column per environment, its header two
                  lines: env title, branch label; one row per project: name(project), then cell(env, project) per
                  environment
repos-as-columns  cell cursor; column 0 "Environment" (20 wide), then one column per project, headed name(project);
                  one row per environment: its label cell the two lines env title and branch label, then its cells
list              cell cursor; columns "Env" (12) | "Project" (20) | "Remote" (30) | "Git status" (20) |
                  "Services" (20); per environment, one row per project:
                    Env        the env title without badge on the environment's first row; empty below
                    Project    name(project)
                    Remote     the worktree's upstream; "—" when None or Absent; "?" magenta when Unreadable
                    Git status cell(env, project)
                    Services   the tmux badge on the environment's first row; empty below
selection         repos-as-rows: (column - 1)th environment, row-th project; column 0 has no environment
                  repos-as-columns: row-th environment, (column - 1)th project; column 0 has no project
                  list: the row's environment and project
every layout holds every environment row and every loaded project entry
```

### Layout cycle

```text
# reference: WS/feature_worktrees.py:260-279, WS/screen.py:254-257; product:dashboard-layout-navigation
cycle_layout   chosen := the next of Auto, ReposAsColumns, ReposAsRows, List, after List Auto; only in memory: the
               configuration and `ws status --json`'s configured_layout are unchanged, and the next launch starts
               from the configured layout again
selection      (env, repo) := selection() before the change; after it, the grid cursor is put on the cell of that
               environment and project in the new layout: the list row of (env, repo) on its "Git status" column;
               a grid cell otherwise. A side that is None, or no longer present, is the first environment or project
while Loading  chosen still advances, and the first Shown draws it; only the selection step is skipped, as the
               reference's cycle key is installed before the first refresh (WS/screen.py:112,
               WS/feature_worktrees.py:267-279)
```

Registered deviation, `decision:workspace-dashboard/overview/reference-corrections`: the reference keeps the cursor's
row and column across the change (WS/feature_worktrees.py:114-122), which can land on another environment or repository.

### Open

```text
# reference: WS/screen.py:269-304; product:dashboard-repository-detail
focus Table   the selected row r: push StandaloneDetail(r.name, launch) (detail-screens.md)
focus Grid    selection() = (Some(env), repo): push WorktreeDetail(env, repo, launch, launch_tmux); (None, _):
              nothing
Loading, or an empty table: nothing
```

### Legend and services panel

```text
# reference: WS/screen.py:91-99, W/service_panel.py:12-28; product:dashboard-workspace-overview
legend          "+N" green " ahead of main"  "-N" yellow " behind main"  "N files" red " uncommitted"
                "[+N, -N]" cyan " ahead/behind tracking"  "[+]" dark orange " upstream not pushed yet"
                "·" dim " clean"  "-" " not held"  "?" magenta " cannot be read"; and when Overview.tmux is Some,
                "●" " tmux running"  "○" " tmux stopped"  "?" " tmux unknown"; each explanation dim; wrapped to
                the width
                # the clean, absent, unreadable, and tmux entries join the reference's five, a text difference
                # under decision:functional-parity, so every mark the overview draws is explained
services panel  "Services  " bold, then per environment, two spaces apart: its tmux badge and a space when there is
                one, then its name; no environment -> "No worktrees" dim
```

### The dashboard topic

```text
# crates/core/topics/dashboard.md, served by `winter-workspace context dashboard`; product:dashboard-freshness,
# decision:workspace-dashboard/freshness-boundary; reference: context/winter/cli/usage/dashboard.md of winter-dev
front matter   id: dashboard; title: The terminal dashboard
states         the screens and their default keys (Actions above and the detail and history screens' keys); the
               layouts and how auto resolves; the marks of the legend; that `ws status --json`'s dashboard block
               shows the configured and resolved layout without the dashboard
freshness      on the next refresh (every 30 s, r): [[project_repository]] and [[standalone_repository]] entries,
               their main_branch and pinned, environments created or destroyed, service_prefix and the tmux
               provider's configuration and declarations; a malformed file keeps the last good configuration and is
               logged; one malformed at launch ends the command with its error
               after a restart: [tui.dashboard] layout, [keybindings], and the configuration and tmux declarations
               the worktree and standalone detail screens read, whose r re-reads git alone
keymap         epic:workspace-dashboard/keymap adds its own section: the action ids, the key grammar, leader,
               timeoutlen, the fixed keys, and its reports
```
