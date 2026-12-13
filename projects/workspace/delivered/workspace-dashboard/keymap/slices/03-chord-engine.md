---
name: chord-engine
external: github:paul-gross/winter#776
depends-on:
  - keymap-build
  - epic:workspace-dashboard/overview
---

# The keymap as a `KeyDispatch`: the chord engine, the natives, and the reports

Implements runtime.md's `KeyDispatch` for `Keymap`, with the session still on `DefaultKeys`. Builds
[dispatch.md](../spec/dispatch.md), Chord engine, Natives, the `native` lookup of Order of a key, step 3, and the
posting of Reports by `opened`; and key-specs.md, Matching's `match`, every fed key normalized. Serves the sequence,
timeout, and prefix-that-is-also-complete bullets of `product:dashboard-keyboard-control`, and the footer's keys of
`product:dashboard-layout-navigation`. A hold of another screen kind is dropped under `decision:functional-parity`, as
dispatch.md, Chord engine, step 0, gives. `KeyDispatch`, `Fed`, `Native`, `Notices`, and the loop that calls them are
`epic:workspace-dashboard/overview`'s.

## Change

- `impl KeyDispatch for Keymap`:
  - `feed` runs steps 0 to 6 of Chord engine: a key completing a sequence fires it; a prefix of a longer sequence is
    held with `deadline = now + timeout`; a key breaking a hold resolves the held keys, then is matched afresh; a single
    fires as `Fed::Action`; any other key is `Fed::Key` with the first native of that key, or none.
  - `deadline` and `fire_due` answer the held deadline and, once `now` reaches it on the same screen kind, the held
    keys' action; a hold of another screen kind is dropped.
  - `native(screen, key)` answers the first native of the key without touching the hold.
  - `natives(screen)` answers a `Native` with `key_text` for each Action with a footer label that is the first native of
    its key, in ACTIONS order; History answers none.
  - `opened(screen, now, notices)` posts that screen kind's reports, each `Severity::Error`, titled `keybindings`,
    lasting 8 s, and changes no binding and no hold.
- No caller changes: `dashboard::run` still builds `DefaultKeys`.

## Acceptance

- A unit test of `feed` with `"workspace.open_log" = "gl"` and `"workspace.cycle_layout" = "g"` and a 1000 ms timeout:
  `g` at 0 ms answers nothing and `deadline` is 1000 ms; `l` at 500 ms answers `Action(workspace.open_log)` and no hold
  remains.
- A unit test: with the same keymap, `g` at 0 ms, then `fire_due` at 999 ms answers nothing and at 1000 ms answers
  `workspace.cycle_layout`, and `deadline` is then None.
- A unit test: with the same keymap, `g` then `r` answers `Action(workspace.cycle_layout)`, then
  `Key { r, native: workspace.refresh }`; `g` then `g` answers `Action(workspace.cycle_layout)` and holds the second
  `g`.
- A unit test: with `"workspace.refresh" = "abc"`, `a`, `b`, then `x` answers only `Key { x, native: None }`.
- A unit test: with `"agent_matrix.refresh" = "qq"`, `q` on `Agents` is held and answers nothing; `fire_due` at the
  deadline answers nothing.
- A unit test: a hold set on `Workspace` is dropped when the next `feed` or `fire_due` names `Worktree`, firing nothing.
- A unit test: every key on `History` answers `Key { key, native: None }`; `Tab` with shift fed on `Workspace` matches a
  binding of `<S-tab>`.
- A unit test of `native`: with a hold on `Workspace`, `native(Worktree, q)` answers `worktree.back` and the hold and
  its deadline are unchanged.
- A unit test of `natives`: with the defaults, the workspace answers `r`, `L`, `t`, `M`, `q` with their labels and
  `natives(History)` is empty; with `"workspace.open_log" = "<leader>l"`, `Log` is absent; with
  `"workspace.open_log" = "r"`, only `Refresh` is on `r`.
- A unit test of `opened` over a `Notices`: the workspace's Invalid, Collision, and Unknown reports are posted in that
  order, each an error titled `keybindings` that expires 8 s after `now`; `opened(History)` posts nothing.
- `cargo dev gate slice` exits 0.

## Out of scope

- Ctrl+C and Ctrl+Q, the delivery of each `Fed` to the screens, and the footer's filter on own keys, taken keys
  (`Screen::takes`), and handled actions (`Screen::handles`): `epic:workspace-dashboard/overview`'s loop, exercised with
  this keymap by `session-keymap`.
