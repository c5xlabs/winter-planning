---
name: repository-detail
external: github:paul-gross/winter#766
depends-on:
  - session-state
  - screens-and-work
  - shared-probes
  - history-screen
code:
  - winter-workspace/crates/core/src/status.rs::against_main
  - winter-workspace/crates/core/src/locations/probe.rs::Status
  - winter-workspace/crates/core/src/termination.rs::GitOperation
---

# Reading and drawing one repository's detail

Adds the read and the drawing both detail screens show below their header: from
[detail-screens.md](../spec/detail-screens.md), Domain, `RepoDetail`, `GraphFrom`, `read_detail`, `RepoDetail::empty`,
`MODIFIED_SHOWN`, `HEAD_GRAPH`, `Status.paths`, `CommitHistoryProbe`, and `git::graph`; Reading a repository; The
repository detail; and the rows of its Architecture changes. Delivers the detail-content bullet of
`product:dashboard-repository-detail`. It draws with the `ratatui-widgets` dependency `history-screen` adds, and reads
`absence`, which `shared-probes` opens. A location the workspace does not hold reads as the reference's empty detail,
with nothing run.

## Change

- `locations/probe.rs`: `Status` gains `paths`, read from the same porcelain output.
- `termination.rs`: `GitOperation` gains `CommitHistoryProbe`, "commit-history probe".
- `git.rs`: `graph`, answering the lines, the failed call as a `RepoError` for `CommitHistoryProbe`, or a git that could
  not run.
- `status.rs`: `against_main` made `pub(crate)`, unchanged.
- `dashboard/detail.rs`: `RepoDetail`, `GraphFrom`, `read_detail` running steps 0 to 3 of Reading a repository with
  `cancelled()` read before each step after the first, `RepoDetail::empty`, and the drawing of The repository detail,
  whose scroll is kept across a new detail and clamped to its graph.
- `structure.md`: the row of `dashboard/detail.rs` and the changed items of the rows of `status`, `git`, and
  `locations/probe`.

## Acceptance

- `workspace:unit-test`: unit tests of `read_detail` over `MemoryFiles` and a scripted `RunPrograms`:
  - porcelain v2 output with staged, unstaged, renamed, and untracked entries gives the branch, the upstream, the
    tracking counts, and the paths with staged entries first, then unstaged ones not already listed, then untracked
    files, a rename by its new path;
  - an empty main branch gives 0 and 0 and no rev-list call; a failing rev-list with `origin/<main>` absent gives 0 and
    0; with it present, a `Repo` cause for `MainAheadBehindProbe`;
  - `BeyondMain` runs
    `git log --graph --decorate --boundary --no-color --no-show-signature --format=%h%d %s
    origin/<main>..HEAD --`;
    when it fails with `origin/<main>` present, the cause is that log call's `RepoError` for `CommitHistoryProbe` with
    its command, cwd, exit, and stderr; with it absent, the HEAD graph runs with `--max-count=30`; a failing HEAD graph
    gives no lines;
  - a missing path gives `RepoDetail::empty` and starts no git; a git that cannot start gives an `Internal` cause;
  - once `cancelled()` is true, no further git call starts.
- `workspace:unit-test`: unit tests of the drawing into `TestBackend`: the three upstream lines, the second dark orange;
  the main line only with a main branch; 17 paths show 15 and `... and 2 more`; a 7-character and a 40-character hex run
  are yellow and a 6-character one is not; no lines read `No commits beyond origin/main.` with a main branch and
  `No commit history.` without; a scroll past the end of a shorter new graph is clamped to its last line.
- `workspace:unit-test`: a unit test: a commit subject holding ESC `]0;x` BEL is drawn with `^[` and `^G`, and no cell
  holds a control character (`engineering:dashboard-work-lifecycle`).
- `workspace:unit-test` and `workspace:component-test`: the existing tests of `status` and `locations::probe` pass
  unchanged.
- `workspace:slice-gate` passes.
