---
name: status-marks
external: github:paul-gross/winter#765
depends-on:
  - overview-collection
---

# The cell rule, environment marks, and refresh status

Adds the marks every screen draws for a read repository or environment, and the refresh status beside them:
[workspace-screen.md](../spec/workspace-screen.md), Cells and Source-checkout marks; from The grid, the env title, the
tmux badge, the branch label, and `PIN`; from Drawing, the refresh status; and `Poll`, `POLL`, and `SPINNER` of its
Domain. The workspace screen and both detail screens draw them. Delivers the marks of
`product:dashboard-workspace-overview` for ahead, behind, uncommitted, tracking divergence, an unpushed upstream, clean,
absent, unreadable, the source checkout, the following branch, and the tmux state, and the countdown of
`product:dashboard-freshness`.

## Change

- `dashboard/workspace.rs` holds the Cell rule over a `Read<Probed>`, the source-checkout mark of a `Project`, the env
  title with its badge, the tmux badge, the branch label, and the refresh status over a `Poll` at `now`, each as a
  styled ratatui `Line` with the named colours and the DIM modifier.
- Every repository string they place goes through `safe`.
- `structure.md` gains the module row of `dashboard/workspace`, with what it may call.

## Acceptance

- `workspace:unit-test`: unit tests of the Cell rule:
  - ahead 2, behind 1, dirty 3 is `+2` green, `-1` yellow, `3 files` red, one space apart; dirty 1 is `1 file`;
  - nothing to show is `·` dim;
  - an upstream other than `origin/<main>` with tracking ahead 1 and behind 0 adds `[+1]` cyan; with no tracking ref and
    ahead 2 adds `[+]` in indexed colour 208; an upstream equal to `origin/<main>` adds neither;
  - `Absent` is `-`; `Unreadable` is `?` magenta.
- `workspace:unit-test`: unit tests of the source-checkout mark: a clean, up-to-date, or absent checkout gives nothing;
  a dirty one gives a space and its cell; an unreadable one `?` magenta.
- `workspace:unit-test`: unit tests of the labels: env `ALPHA` running is `Alpha ●`, stopped `○`, unknown `?`, inactive
  no badge; a following branch `feature/x` with two others is `feature/x+2`, none `—`, an unreadable environment `?`.
- `workspace:unit-test`: unit tests of the refresh status: running since 250 ms ago is the third spinner frame cyan and
  `refreshing…` dim; finished 12 s ago is `18s`, 40 s ago `0s`.
- `workspace:slice-gate` passes.
