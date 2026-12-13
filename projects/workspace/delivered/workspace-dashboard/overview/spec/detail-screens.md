# Detail screens

The worktree detail of one environment, the standalone detail of one workspace-table repository, and the repository
detail both show below their header: what each reads, the git calls, when it reads again, and how a failure leaves the
screen. The workspace screen that opens them, the `Cell` rule, the tmux badge, the branch label, and the refresh status
are [workspace-screen.md](./workspace-screen.md); the environment read is [collection.md](./collection.md), Environment;
`Work`, `Screen`, and `safe` are [runtime.md](./runtime.md); the root spans are
[session-tracing.md](./session-tracing.md); failures go through `capture` of [error-history.md](./error-history.md). The
worktree probe and `against_main` are
[status.md](../../../../delivered/parallel-workspaces/coordinated-git/spec/status.md)'s. Reference locations are paths
under `tools/winter-cli/src/winter_cli/` of the `winter-dev` repository at `6c2eca0`; "WD" is
`modules/tui/screens/worktree_detail/screen.py`, "SD" `modules/tui/screens/standalone_detail/screen.py`, "RDV"
`modules/tui/widgets/repo_detail_view.py`, "RRR" `modules/workspace/internal/read_repo_repository.py`.

## Domain

```rust
// crates/core/src/dashboard/detail.rs — product:dashboard-repository-detail, engineering:dashboard-work-lifecycle
/// ScreenKind::Worktree. Every read uses `launch` and `tmux`: the screen never reloads the configuration or the
/// tmux declarations (decision:workspace-dashboard/freshness-boundary).
pub(crate) struct WorktreeDetail {
    id: u64,
    env: String,
    launch: Arc<Workspace>,
    tmux: Option<TmuxSetup>,               // the workspace screen's launch_tmux (workspace-screen.md, Open)
    rows: Vec<(String, Read<Probed>)>,     // one per launch project entry, in project order
    header: Option<(EnvState, Option<TmuxState>)>,   // None before the first accepted refresh
    focused: Option<String>,               // the repository the detail is of
    cursor: usize,
    pane: Pane,                            // which pane on_key's movement keys move
    detail: Option<RepoDetail>,
    scroll: usize,                         // first graph line shown, kept across loads, clamped to the graph
    poll: Poll,                            // as the workspace screen's
}
enum Pane { Table, Graph }
/// ScreenKind::Standalone. `name` is a workspace-table row's name: the workspace root's, product, harness, or a
/// declared standalone's.
pub(crate) struct StandaloneDetail { id: u64, name: String, launch: Arc<Workspace>, detail: Option<RepoDetail>,
    scroll: usize, poll: Poll }

/// What the repository detail shows. reference: RRR:441-480, modules/workspace/models RepoStatusAndHistory
pub(crate) struct RepoDetail {
    pub name: String,
    pub branch: Option<String>,
    pub upstream: Option<String>,
    pub tracking: Option<(u64, u64)>,      // ahead, behind the upstream; None when git did not count them
    pub main_branch: String,
    pub ahead: u64, pub behind: u64,       // against origin/<main_branch>
    pub paths: Vec<String>,                // the changed paths (git status, below)
    pub graph: Vec<String>,                // the commit graph's lines
}
pub(crate) enum GraphFrom { BeyondMain, Head }
/// The detail of the checkout at `path`, under one `git status` operation span of `name`, as status::probe opens one.
/// A path absence answers Some for is RepoDetail::empty, with nothing run.
pub(crate) fn read_detail(ports: &WorkerPorts<'_>, name: &str, path: &Path, main_branch: &str, from: GraphFrom)
    -> Result<RepoDetail, Cause>;
impl RepoDetail {
    /// branch, upstream, tracking None; ahead, behind 0; no path or graph line: the reference's empty read of a
    /// location that does not exist or is no repository (RRR:528-529,565-566)
    pub(crate) fn empty(name: &str, main_branch: &str) -> RepoDetail;
}

pub(crate) const MODIFIED_SHOWN: usize = 15;   // RDV:100-106
pub(crate) const HEAD_GRAPH: usize = 30;       // RRR:663
```

```rust
// crates/core/src/locations/probe.rs — Status gains the changed paths, which status reads from the same output
pub(crate) struct Status { /* as today, and: */
    /// The paths of the staged entries in output order, then those of the unstaged ones not already listed, then
    /// the untracked files; a renamed or copied entry by its new path; each lossy UTF-8. reference: RRR:53-59
    pub paths: Vec<String>,
}
// crates/core/src/termination.rs — GitOperation gains CommitHistoryProbe ("commit-history probe")

// crates/core/src/git.rs — the commit graph's call (Reading a repository, step 3). Opens no span: read_detail's
// status span holds it, as head_subject's caller holds its.
/// `git log --graph --decorate [--boundary] [--max-count=<n>] --no-color --no-show-signature --format=%h%d %s <rev>
/// --` at `path`: Ok(Ok(lines)) on exit 0; Ok(Err(e)) on a non-zero exit, e the failed call as a RepoError for
/// CommitHistoryProbe on `name`, with its command, cwd, exit, and stderr, as locations::probe's `failed` builds one
/// (reference: RRR:631-637, from_git); Err for a git that could not run.
pub(crate) fn graph(programs: &dyn RunPrograms, path: &Path, name: &str, rev: &str, boundary: bool,
    max_count: Option<usize>) -> Result<Result<Vec<String>, Box<RepoError>>, GitFailure>;
```

`Outcome` ([runtime.md](./runtime.md), Work) gains `Environment(EnvState, Option<TmuxState>, Vec<TargetFailure>)`,
`RepoDetail { repo: String, read: Result<RepoDetail, Cause> }`, and `Standalone(Option<Result<RepoDetail, Cause>>)`,
`None` when the launch configuration has no row of that name.

## Interfaces

### Reading a repository

```text
# reference: RRR:505-567,569-581,600-619,621-666, RRR:37,157-189; read_detail, cwd = path
0  absence(ports.files, path) Some -> Ok(RepoDetail::empty(name, main_branch)); before each later step,
   ports.cancelled() true -> the read returns what it has, which accepts drops (runtime.md, Work, cancelled)
1  git status --porcelain=v2 --branch --untracked-files=all -z       locations::status; non-zero -> Cause::Repo
   (StatusProbe): branch, upstream, tracking, paths, unborn
2  ahead, behind   status.rs's against_main: 0, 0 when main_branch is empty or the branch is unborn; else
   git rev-list --left-right --count origin/<main>...HEAD; on a non-zero exit,
   git rev-parse --verify --quiet origin/<main>: exit 0 -> Cause::Repo (MainAheadBehindProbe); else 0, 0
3  graph
   BeyondMain with main_branch non-empty:
     git log --graph --decorate --boundary --no-color --no-show-signature --format=%h%d %s origin/<main>..HEAD --
     (git::graph, boundary, no max-count)
     Ok(Err(e)) -> git rev-parse --verify --quiet origin/<main>: exit 0 -> Cause::Repo(e), the failed log call;
     else the HEAD graph
   Head, or BeyondMain with main_branch empty: the HEAD graph
     git log --graph --decorate --max-count=30 --no-color --no-show-signature --format=%h%d %s HEAD --
     (git::graph, no boundary, max-count HEAD_GRAPH)
     Ok(Err(_)) (no commit yet) -> no lines
   lines   stdout split at "\n", lossy UTF-8, the empty last line dropped; the boundary commit (glyph "o") stays;
           those of `%h%d %s`, as the reference strips its NUL and two trailing fields (RRR:157-189)
   --no-color and --no-show-signature keep a colour or signature setting of the user's configuration out of the lines
a git that cannot be started -> Cause::Internal (registered deviation, decision:reference-crashes, below)
```

### The repository detail

```text
# reference: RDV:120-182; every string through safe (engineering:dashboard-work-lifecycle)
info, top to bottom, sized to its content
  name                       bold
  "Branch:   " branch        "—" when None
  upstream line              None:                       "Upstream: " + "none" dim
                             Some(u), tracking None:     "Upstream: <u> configured, not yet pushed/fetched", dark orange
                             Some(u), tracking (a, b):   "Upstream: tracking <u> — ahead <a>, behind <b>"
  main line                  main_branch non-empty: "vs origin/<main>:" dim + " ahead <ahead>, behind <behind>"
  modified                   paths non-empty: a blank line, "Modified (<len>):" bold, then "  <path>" for the first
                             MODIFIED_SHOWN, then "  ... and <len - 15> more" when more remain
graph, the remaining height, scrolled by `scroll`
  lines                      as read, one per row; each maximal run of 7 to 40 characters of [0-9a-f] between word
                             boundaries yellow
  no lines                   main_branch non-empty: "No commits beyond origin/<main>." dim;
                             else "No commit history." dim
  scroll                     kept when a new detail arrives, clamped so it never passes the last line, as the
                             reference's scroll area keeps its offset (RDV:163-171)
before the first accepted load the body is empty
```

### The worktree detail

```text
# reference: WD:79-265; product:dashboard-repository-detail; runtime.md (Work: polls, cancelled, accepts)
opened        by the workspace screen's open with (env, repo, launch, launch_tmux): focused := repo; pane := Table
first on_tick start a refresh; poll.next := now + POLL; then as the workspace screen's poll: every 30 s, never while
              a refresh of this screen runs, and on r, which supersedes the one that runs
refresh       work.start(id, Refresh, REFRESH_WORKTREE, task); task: collect::environment(ports, &launch, &env,
              tmux.as_ref()): the repositories re-read with the launch configuration and declarations, never the files
on_done Environment(state, tmux, failures)
  each failure f -> capture { "WorktreeDetailScreen(<env>).refresh(<f.target>)", f.repository, f.cause,
  f.cause.title() }
  header := (state, tmux)
  state Unreadable -> rows and detail stay as they were                    # WD:112-115,139-142
  state Read { cells, .. }
    rows := (name, cell) for each launch project entry, in project order
    focused := itself when it names a row; else the first row's name; None with no row
    the row names differ from the previous refresh's -> cursor := the focused row
    focused Some -> start a detail load (below)
  poll finished
row change    any move of the cursor to another row: focused := that row's name; start a detail load
detail load   work.start(id, Detail, LOAD_REPO_DETAIL, task); task: read_detail(ports, focused, <root>/<env>/<focused>,
              the project's main_branch, BeyondMain); a load started while one runs supersedes it
on_done RepoDetail { read: Ok(d) }   detail := d; scroll kept, clamped to the new graph
on_done RepoDetail { read: Err(c) }  capture { "WorktreeDetailScreen(<env>).load_repo_detail(<repo>)", Some(repo), c,
              "git error" }; detail and scroll stay as they were (parity, WD:248-254)
```

Registered deviation, `decision:workspace-dashboard/overview/reference-corrections`: the poll of the worktree and the
standalone detail starts no refresh while one runs there, and r still starts one at once, replacing it; the reference's
30 s interval starts one regardless (WD:98, SD:94, `set_interval`; DSS:54-57).

Registered deviation, `decision:workspace-dashboard/overview/reference-corrections`: a detail load started for a row the
cursor has since left is superseded and its `Done` dropped, so the detail below the table is always that of the newest
selection; the reference applies whichever load finishes last (WD:236-261).

Registered deviation, `decision:workspace-dashboard/overview/reference-corrections`: an unreadable worktree is a row
whose Branch is "?" and Status "?" magenta; the reference leaves it out of the table (WD:117-127). Registered deviation,
`decision:workspace-dashboard/overview/reference-corrections`: a worktree the environment does not hold is a row whose
Status is "-", where the reference shows it clean (RRR:528-529); its detail is the reference's empty one. Registered
deviation, `decision:workspace-dashboard/overview/reference-corrections`: an environment directory that cannot be listed
reads Unreadable, its header "?", where the reference reads each worktree in it as absent and clean.

Registered deviation, `decision:reference-crashes`: a git that cannot be started ends the reference's refresh or load
worker with an unhandled exception (WD:112,139,252 catch only `RepoError`); here it is captured, and the rows or the
detail stay as they were.

```text
# drawing, top to bottom; reference: WD:79-87,159-215, modules/tui/styles/app.tcss:64-91
session.title header
title bar     "  " + env title (workspace-screen.md, The grid) + "  " + branch label, where no branch reads
              "disconnected" and an Unreadable state "?"; the refresh status at the right; empty before the first
              refresh ends
table         half the remaining height; row cursor; columns Repo | Branch | Status
                Repo     the repository's name
                Branch   the row's branch, "—" when None or Absent; "?" magenta for Unreadable
                Status   the Cell rule (workspace-screen.md, Cells)
detail        the other half: the repository detail of focused
```

```text
# keys, DefaultKeys for ScreenKind::Worktree, each native; reference: modules/tui/keybindings/actions.py:74-82,
# WD:267-284
worktree.refresh        r   start a refresh, superseding one that runs
worktree.open_log       L   push the history screen
worktree.back           q   Transition::Pop
worktree.cursor_down    j   the table's cursor down a row, whichever pane has focus; cursor_up k, up a row
worktree.cursor_left    h   scroll the table one column of cells left; cursor_right l, right (a row cursor)
own_footer is empty; the natives follow it: r, L, q (runtime.md, Key dispatch, footer)
```

```text
# on_key: the one list of the keys this screen takes before a native; takes(key) is true exactly for these, in the
# present pane. Every other key -> None. Each answers Some(Stay). reference: Textual 8.2.4 screen.py:270-273,
# widgets/_data_table.py:273-284, containers.py:47-58 (the graph's VerticalScroll), RDV:169-171
any pane     Tab, BackTab          pane := the other one
pane Table   Up, Down              the cursor one row (a row change)
             PageUp, PageDown      the cursor by the table's visible height in rows, clamped (a row change)
             Ctrl+Home, Ctrl+End   the cursor to the first or last row (a row change)
             Left, Right           scroll the table one column of cells left or right
             Home, End             scroll the table fully left or right
             Enter                 nothing: a selected row opens nothing here
pane Graph   Up, Down              scroll one line
             PageUp, PageDown      scroll one graph height
             Home, End             scroll to the first or last line
             Left, Right, Ctrl+PageUp, Ctrl+PageDown   nothing: the graph does not scroll sideways
```

### The standalone detail

```text
# reference: SD:74-148; product:dashboard-repository-detail; runtime.md (Work: polls, cancelled, accepts)
opened        by the workspace screen's open with (name, launch)
first on_tick start a refresh; poll as the worktree detail's
refresh       work.start(id, Refresh, REFRESH_STANDALONE, task); task: the row named `name` among
              collect::table_targets(ports.files, &launch); none -> Standalone(None); else read_detail(ports, name,
              its path, its main_branch, Head)
on_done Standalone(None)          nothing changes and nothing is recorded: the launch configuration has no such row
                                  (SD:105-108)
on_done Standalone(Some(Ok(d)))   detail := d; scroll kept, clamped to the new graph
on_done Standalone(Some(Err(c)))  capture { "StandaloneDetailScreen(<name>).refresh", Some(name), c, "git error" };
                                  detail stays as it was; a git that cannot be started is captured so, under
                                  decision:reference-crashes (SD:111 catches only RepoError)
absent        a location that does not exist or is no repository: the empty detail, "detached → no upstream",
              nothing recorded, as in the reference (RRR:528-529)
main line     an implicit repository has no main branch: no main line, and its graph is HEAD's; a declared
              standalone's is its entry's (SD:96-97, modules/workspace/repository_factory.py:77-84,103-121)
every on_done poll finished
drawing       session.title header; title bar "  " + name bold + "  " + (branch or "detached") + "  " + dim
              "→ " + (upstream or "no upstream"), from the detail; empty before the first accepted refresh; the
              refresh status at the right; then the repository detail
keys          standalone.refresh r (superseding a refresh that runs), standalone.open_log L, standalone.back q
              (actions.py:84-88); own_footer is empty, the natives follow it: r, L, q
on_key        the one list, the graph being the screen's one focusable widget; takes(key) is true exactly for these;
              every other key -> None; each answers Some(Stay):
                Up, Down            scroll one line
                PageUp, PageDown    scroll one graph height
                Home, End           scroll to the first or last line
                Left, Right, Ctrl+PageUp, Ctrl+PageDown, Tab, BackTab    nothing
```

### Architecture changes

```text
# context/architecture/structure.md of winter-workspace (runtime.md, Architecture changes)
dashboard/detail.rs  calls locations::probe (status), status (against_main), git (graph, quiet_verified), targets
                     (absence), and dashboard/collect.rs (environment, table_targets)
status.rs            against_main becomes pub(crate), unchanged
git.rs               gains graph (Domain)
locations/probe.rs   Status gains paths (Domain)
```
