---
name: worktree-detail
external: github:paul-gross/winter#767
depends-on:
  - overview-collection
  - status-marks
  - repository-detail
  - history-screen
  - default-keys
---

# The worktree detail screen

Adds the detail of one environment: `WorktreeDetail` and `Pane` of [detail-screens.md](../spec/detail-screens.md),
Domain, and The worktree detail, its flow, drawing, keys, and `on_key`. Delivers the opening, environment-detail,
refresh, and failure bullets of `product:dashboard-repository-detail` for a worktree, reading the launch configuration
and tmux setup under `decision:workspace-dashboard/freshness-boundary`. The poll rule, the newest selection, the
unreadable and absent rows, and the unreadable environment are registered deviations under
`decision:workspace-dashboard/overview/reference-corrections`; a git that cannot start is under
`decision:reference-crashes`.

## Change

- `dashboard/detail.rs` gains `WorktreeDetail`, `ScreenKind::Worktree`, built with (env, repo, launch, launch tmux
  setup), implementing `Screen`: a refresh at its first tick, every 30 s, and on r, under the root
  `dashboard refresh worktree`, through `collect::environment`; a detail load under `dashboard load repo detail` on each
  row change; captures named as the flow gives them.
- The poll starts nothing while a refresh of the screen runs; r supersedes it.
- `Outcome` gains `Environment` and `RepoDetail`.
- `SessionFiles`, a test double in core's test configuration beside `MemoryFiles`: one lock-guarded store implementing
  `ReadFiles` and `WriteFiles`, which a test edits while a session's workers read it, with a read gate the test
  releases, so a check made before a load ends is deterministic. The screens of this epic and of
  `epic:workspace-dashboard/agent-view` are tested over it.
- The drawing: title bar, table, and detail as the flow's drawing block gives them.
- `on_action` and `handles` for `worktree.refresh`, `worktree.open_log`, `worktree.back`, and the four cursor actions;
  `on_key` and `takes` for exactly the keys its list gives per pane; `own_footer` empty.
- The `dashboard/detail.rs` row of `context/architecture/structure.md` gains its call to `dashboard/collect.rs`'s
  `environment` (detail-screens.md, Architecture changes).

## Acceptance

`workspace:unit-test`: unit tests driving the screen through `Screen` with a `Work` inside a `thread::scope`,
`SessionFiles`, a scripted `RunPrograms`, a `MemoryHost` clock, and `TestBackend`:

- Opened on `api`, the cursor is on the `api` row and the detail below is `api`'s; opened on a repository the launch
  configuration no longer lists, the first row is selected; opened on a worktree the environment does not hold, that row
  stays selected and is shown absent.
- Rows list every launch project in order: an unreadable worktree with Branch and Status `?` magenta, an absent one with
  Branch `—` and Status `-`, whose detail is the empty one with no git started.
- Moving the cursor twice starts two loads; the first load's `Done` is dropped and the detail is the second row's.
- The first tick refreshes; ticks at 30 s and 60 s refresh again; a poll while the refresh runs starts none; r while one
  runs starts one and the older `Done` is dropped.
- `SessionFiles` itself: a write the test makes is read by the next worker read; a read held at the gate returns once
  the test releases it, and not before.
- With the configuration file edited in `SessionFiles` after opening, a refresh reads the launch configuration; no tmux
  declaration is read by the screen.
- A failing detail load is captured as `WorktreeDetailScreen(<env>).load_repo_detail(<repo>)` titled `git error`, and
  the detail and scroll shown before stay; a refresh failure of a worktree is captured with its target.
- An environment whose directory cannot be listed shows `?` in the title bar and keeps the rows shown before.
- The title bar reads the env title, its badge, and the branch label, `disconnected` with no branch.
- `on_key`: in pane Table, Up and Down move the cursor and load the new row; in pane Graph they scroll; Tab and BackTab
  switch the pane; `x` answers `None`; `takes` is true for exactly the list of its pane. `j`, through
  `worktree.cursor_down`, moves the cursor in either pane; `h` scrolls the table.
- L pushes the history screen; q pops.
- A `Done` arriving after the screen was popped is not delivered.
- `workspace:slice-gate` passes.
