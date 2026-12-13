---
name: standalone-detail
external: github:paul-gross/winter#768
depends-on:
  - overview-collection
  - status-marks
  - repository-detail
  - history-screen
  - default-keys
---

# The standalone detail screen

Adds the detail of one workspace-table repository: `StandaloneDetail` of [detail-screens.md](../spec/detail-screens.md),
Domain, and The standalone detail. Delivers the open-from-table, refresh, and failure bullets of
`product:dashboard-repository-detail` for the workspace root, product, harness, and declared standalones, reading the
launch configuration under `decision:workspace-dashboard/freshness-boundary`. The poll rule is a registered deviation
under `decision:workspace-dashboard/overview/reference-corrections`; a git that cannot start is under
`decision:reference-crashes`.

## Change

- `dashboard/detail.rs` gains `StandaloneDetail`, `ScreenKind::Standalone`, built with (name, launch), implementing
  `Screen`: a refresh at its first tick, every 30 s while none runs, and on r, under the root
  `dashboard refresh standalone`, resolving the row among `collect::table_targets` and reading it with its entry's main
  branch and `GraphFrom::Head`.
- `Outcome` gains `Standalone`.
- The title bar, the repository detail, `on_action` and `handles` for its three actions, and the `on_key` list of the
  flow; `own_footer` empty.
- The `dashboard/detail.rs` row of `context/architecture/structure.md` gains its call to `dashboard/collect.rs`'s
  `table_targets` (detail-screens.md, Architecture changes).

## Acceptance

`workspace:unit-test`: unit tests driving the screen through `Screen` with a `Work` inside a `thread::scope`,
`MemoryFiles`, a scripted `RunPrograms`, a `MemoryHost` clock, and `TestBackend`:

- A declared standalone with main branch `main` shows its main line and the HEAD graph of at most 30 commits; `product`
  shows no main line and the HEAD graph.
- The title bar reads `<name>  <branch>  → <upstream>`, with `detached` and `no upstream` where they are missing.
- A name no longer among the launch configuration's rows changes nothing and records nothing.
- A missing location shows the empty detail, `detached → no upstream`, records nothing, and starts no git.
- A failing read is captured as `StandaloneDetailScreen(<name>).refresh` titled `git error`, and the detail shown before
  stays; a git that cannot start is captured the same way.
- L pushes the history screen; q pops.
- A poll while a refresh runs starts none; r supersedes it; the scroll is kept across refreshes, clamped.
- `on_key`: Up, Down, PageUp, PageDown, Home, and End scroll the graph; Left, Right, Ctrl+PageUp, Ctrl+PageDown, Tab,
  and BackTab change nothing; each answers `Some`; `x` answers `None`; `takes` matches exactly.
- `workspace:slice-gate` passes.
