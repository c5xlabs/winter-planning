---
name: default-keys
external: github:paul-gross/winter#761
depends-on:
  - terminal-port
  - screens-and-work
---

# Default key dispatch and the footer

Adds the dispatch seam and the default bindings: `Fed`, `KeyDispatch`, `Native`, and `DefaultKeys` of
[runtime.md](../spec/runtime.md), Domain, and Key dispatch, with the System row of `dashboard/keys.rs`. Each action's
id, screen, default key, and footer label are those of the registry of [actions.md](../../keymap/spec/actions.md) of
`epic:workspace-dashboard/keymap`, as [workspace-screen.md](../spec/workspace-screen.md), Actions, and
[detail-screens.md](../spec/detail-screens.md), the keys of each detail, use them. Delivers the footer bullet of
`product:dashboard-layout-navigation`. The keymap's `Keymap` later implements the same trait
(`epic:workspace-dashboard/keymap`).

## Change

- `KeyDispatch`, `Fed`, and `Native` as the Domain gives them.
- `DefaultKeys`: per screen kind, one native binding per action of the registry at its default key, the agent view's
  included, with its footer label and whether the footer shows it; `feed` answers `[Key { key, native }]`, `deadline`
  `None`, `fire_due` nothing, `native` the action at that key, and `opened` reports nothing.
- `structure.md` gains the module row of `dashboard/keys`.
- The footer rule of Key dispatch: the screen's `own_footer`, then each `Native` whose key no own key repeats, that the
  screen does not take, whose action the screen handles (`Screen::handles`), and that is not Ctrl+C or Ctrl+Q.

## Acceptance

- `workspace:unit-test`: unit tests of `DefaultKeys`:
  - `feed(Workspace, r)` answers `Key { r, native: workspace.refresh }`; `feed(Workspace, x)` answers `native: None`;
    Enter on Workspace answers `worktree.open_detail`, Ctrl+K `workspace.jump_prev`, Ctrl+J `workspace.jump_next`;
  - `h` on Worktree answers `worktree.cursor_left`, and `h` on Workspace `None`;
  - `deadline` is `None` and `fire_due` answers nothing after any feed;
  - `natives(Workspace)` is r Refresh, L Log, t Cycle layout, M Agent matrix, q Quit, in that order; `natives(Agents)`
    holds r and i.
- `workspace:unit-test`: unit tests of the footer with a test screen that handles every action: with no own keys and
  nothing taken, Workspace shows r, L, t, M, q and Worktree and Standalone r, L, q; Enter, Ctrl+K, Ctrl+J, h, j, k, and
  l never show; a screen whose `takes(r)` is true hides r; an own key r hides the native r; a screen that does not
  handle `workspace.open_agent_matrix` hides M.
- `workspace:slice-gate` passes.

## Out of scope

- Remapping, sequences, and reports: `epic:workspace-dashboard/keymap`.
- Handling the agent view's actions, and `M` opening it: `epic:workspace-dashboard/agent-view`.
