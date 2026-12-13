---
name: session-keymap
external: github:paul-gross/winter#777
depends-on:
  - chord-engine
  - epic:workspace-dashboard/overview
---

# The dashboard dispatches keys through the keymap built at launch

Switches the session's `KeyDispatch` from `DefaultKeys` to `Keymap`, built once at runtime.md, The session, step 3, from
`launch.config.keybindings`. Builds the launch half of [dispatch.md](../spec/dispatch.md), Build, and its Order of a
key, and the when of Reports, against the loop `epic:workspace-dashboard/overview` lands. Delivers every bullet of
`product:dashboard-keyboard-control` end to end: rebinding, sequences and their timeout, a reported invalid, unknown, or
colliding binding that discards no other, Ctrl+C quitting whatever the keymap holds or is holding, the fixed keys of the
failure history and of a screen of the agent view's kind, and bindings read at launch alone under
`decision:workspace-dashboard/freshness-boundary`. The second action of a feed is dropped after a transition under
`decision:functional-parity`, as Order of a key, step 3, gives. This is the switch step of replacing `DefaultKeys`
(dispatch.md, System); `retire-default-keys` removes it.

## Change

- `dashboard::run` builds `Keymap::build(&session.launch.config.keybindings)` at step 3 in place of `DefaultKeys`; a
  `ConfigError::Leader` ends the command `Termination::Config`, exit 1, before the terminal opens, as a failed load
  does.
- Each screen's reports post as notices when it is placed on the stack (step 5 and each Push); keys reach the screens in
  the order of dispatch.md, Order of a key; the footer shows the keymap's natives.
- Nothing rebuilds the keymap: refreshes reload the configuration for the overview alone.
- The `keymap` module's dead-code allowance of `key-specs` and its sentence in the Lint attributes paragraph of
  `context/standards/rust.md` are removed: `dashboard::run` now reaches every item.
- The dead-code allowance `epic:workspace-dashboard/overview` leaves on `Fed::Action`, which only the `Keymap`
  constructs, and its mention in the Lint attributes paragraph of `context/standards/rust.md` are removed; the
  overview's paragraph itself goes only when it names no other allowance.
- `DefaultKeys` stays, unused by `dashboard::run`, under a temporary `#[allow(dead_code, reason = "...")]` whose reason
  names its retirement, and the Lint attributes paragraph gains a sentence naming that allowance and that
  `retire-default-keys` removes it.

## Acceptance

- A unit test of `dashboard::run` over a ScriptedTerminal and a `SessionFiles` workspace
  (`epic:workspace-dashboard/overview`) whose `[keybindings.bindings]` holds `"workspace.open_log" = "<leader>l"`: `\`
  then `l` within 1000 ms of the scripted clock pushes the failure history; `L` pushes nothing; the workspace footer has
  no `Log` entry.
- A unit test: with `"workspace.cycle_layout" = "g"` and `"workspace.open_log" = "gl"`, `g` alone cycles the layout once
  the scripted clock passes 1000 ms, and not before.
- A unit test: with `"app.quit" = "x"` and `"workspace.refresh" = "<C-c>"`, Ctrl+C ends the session with
  `Termination::Success`, and so does Ctrl+Q typed on a worktree detail, whose `q` is back.
- A unit test: `"workspace.refresh" = "<C-r"`, `"nope" = "y"`, and `"worktree.refresh" = "q"` give, on the first frame,
  notices for the workspace's Invalid and Unknown reports and none for the worktree; `r` still refreshes; opening a
  worktree detail shows its Collision notice, and opening it again shows it again; the failure history shows none; no
  report enters the failure history.
- A unit test: with `"history.clear" = "x"`, `c` on the failure history still clears it and `x` does nothing.
- A unit test of `Keymap::feed`: with `"agent_matrix.refresh" = "q"`, `q` on `Agents` answers
  `Key { q, native: agent_matrix.refresh }`, so the screen's `on_key` sees `q` before the native; and a unit test of the
  footer's composition (runtime.md, Key dispatch, footer) over that keymap and a test screen of kind `Agents` whose own
  key is `q`: the footer shows that own `q` alone for `q`.
- A unit test: with `"workspace.open_log" = "gl"`, `g` is held, then Ctrl+C ends the session with `Termination::Success`
  and no screen is pushed.
- A unit test: with `"workspace.refresh" = "j"`, `j` moves the overview grid's cursor while the grid has focus and
  starts no refresh.
- A unit test: with `"workspace.open_log" = "gl"` and `"workspace.cycle_layout" = "g"`, `g` then `c` pushes nothing,
  cycles the layout, and hands `c` to the workspace's `on_key`; with `"workspace.open_log" = "g"` bound as a single and
  `"workspace.refresh" = "gx"`, `g` then `c` pushes the failure history and `c` clears it, the key reaching the new top
  screen's `on_key`.
- A unit test of `dashboard::run`: with `"worktree.open_detail" = "g"` and `"workspace.refresh" = "gx"`, `g` then `L` on
  a shown workspace pushes the worktree detail, and `L` then pushes the failure history through
  `keys.native(Worktree, L)`.
- A unit test of `dashboard::run`: with `"workspace.open_log" = "g"`, `"workspace.refresh" = "gx"`,
  `"workspace.cycle_layout" = "c"`, and `"workspace.open_agent_matrix" = "zc"`, `g` then `c` pushes the failure history
  and the layout does not cycle: the second `Fed::Action` of that feed is dropped.
- A unit test over `SessionFiles` (`epic:workspace-dashboard/overview`): the workspace's `[keybindings.bindings]` is
  edited after launch, then `r` refreshes; the launch bindings still apply and no new report is posted.
- A unit test: a leader of `"<foo>"` ends `dashboard::run` with `Termination::Config` naming `keybindings.leader`, and
  the ScriptedTerminal is never opened.
- `workspace:slice-gate` passes with no dead-code allowance on `dashboard::keymap` or `Fed::Action`.

## Out of scope

- Removing `DefaultKeys`: `retire-default-keys`.
- The documentation of the keymap and the real-terminal check: `keymap-topic-and-manual-check`.
