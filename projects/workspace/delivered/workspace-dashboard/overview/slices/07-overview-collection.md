---
name: overview-collection
external: github:paul-gross/winter#763
depends-on:
  - shared-probes
  - screens-and-work
---

# One tolerant overview refresh

Adds what one refresh of the overview reads: [collection.md](../spec/collection.md), Domain, its `dashboard/collect.rs`
row of Architecture changes, and Configuration, Overview, Environment, Tmux, and Layout resolution of Flow. Delivers
`engineering:dashboard-tolerant-collection`; the overview's part of `engineering:dashboard-observation-consistency` and
`engineering:bounded-fan-out`; the reads behind the table, unreadable, absent, following, and tmux bullets of
`product:dashboard-workspace-overview`; the configuration bullets of `product:dashboard-freshness` under
`decision:workspace-dashboard/freshness-boundary`; and the automatic layout of `product:dashboard-layout-navigation`.
The unreadable, absent, and tmux readings are registered deviations under
`decision:workspace-dashboard/overview/reference-corrections`; an unlistable environment and a git that cannot start are
under `decision:reference-crashes`.

## Change

- `dashboard/collect.rs` holds `Overview`, `Read`, `TableRow`, `CheckoutRead`, `Project`, `Environment`, `EnvState`,
  `Following`, `TmuxState`, `TmuxSetup`, `TargetFailure`, `RefreshFailure`, `TMUX_ANSWER`, `overview`, `environment`,
  and `table_targets`, as the Domain gives them; `Outcome` gains `Overview`.
- `overview` runs steps 1 to 8: the configuration with its last-good fallback, the registry, the targets in order, one
  `fan_out` of `STATUS_PROBES` over every path and each environment's tmux probe, each target marked alone, the
  following branch, and the layout. Each task reads `cancelled()` before it runs git. A `fan_out` task's panic is
  re-raised on the worker.
- `environment` reads one environment with the configuration and tmux setup its caller holds; `table_targets` answers
  the table's targets unprobed.
- The Tmux flow: inactive where `configured` is false; the declarations loaded once per refresh with their warnings
  dropped; the provider's session name per environment; `has_session` within 2 s; each failure a `TargetFailure`.
- Nothing is written, and no `Diagnostics` record is made for a target.
- The dead-code allowance `shared-probes` put on `configured` and `has_session` is removed, and the `rust.md` paragraph
  no longer names them.

## Acceptance

`workspace:unit-test`: unit tests over `MemoryFiles`, a scripted `RunPrograms`, and a `MemoryHost`, each calling
`overview` or `environment` with `WorkerPorts` of the test's own:

- Three environments of two projects, one worktree's status call exiting 128: that cell is `Unreadable` with exactly one
  `TargetFailure` naming `<env>/<project>` and its `Repo` cause, and every other cell is `Ok`.
- A worktree whose directory does not exist is `Absent`, no git call is made for it, and no failure is recorded.
- The table holds the workspace root, product, harness, then each declared standalone, in that order; a standalone whose
  status call fails is `Unreadable` with one failure; one whose path is missing is `Absent`.
- A source checkout whose call fails is `Unreadable` with a failure naming `projects/<name>`.
- An environment directory whose listing fails is `Unreadable` with a failure naming it, and the other environments are
  read.
- A git that cannot be started marks its target `Unreadable` with an `Internal` cause, and the refresh goes on.
- A configuration made malformed after a good one: the overview reads the last good one, `config_failure` holds the
  error, and the result is `Ok`; with the registry unreadable too, the `RefreshFailure` carries both.
- A project entry and an environment added between two calls appear in the second; removed, they are gone.
- Following: worktrees on `feature/a`, `feature/a`, and `feature/b` give `feature/a` with one other; none following
  gives no branch.
- Tmux: with the provider not configured, every `tmux` is `None` and tmux is never called; each environment's call
  targets `=<service_prefix>-<env>:`, exit 0 reading `Running` and `can't find session` `Stopped`; a declared
  `session_prefix` replaces the service prefix in that target; declarations that fail to load make every environment
  `Unknown` with one failure naming `tmux`; a `has-session` that hangs past 2 s makes that environment `Unknown` with a
  failure naming `<env>/tmux`; tmux missing from `PATH` makes every environment `Unknown`.
- With slow scripted git answers, no more than 8 git calls are in flight at once.
- Once `cancelled()` turns true, no further git call starts.
- A scripted panic in one probe task panics the calling worker.
- For the same scripted repositories, each worktree's, source checkout's, and standalone's branch, ahead, behind, and
  dirty equal those `ws status`'s `collect` reads, and `Overview.auto` equals its resolved layout.
- `workspace:architecture` passes with the row of `dashboard/collect.rs`.
- `workspace:slice-gate` passes.

## Out of scope

- Drawing what a refresh read, capturing its failures, and polling: `workspace-screen`.
