---
name: keymap-build
external: github:paul-gross/winter#775
depends-on:
  - key-specs
  - epic:workspace-dashboard/overview
code:
  - winter-workspace/crates/core/src/termination.rs::ConfigError
---

# The action registry and resolving `[keybindings]` into a keymap

Adds the remappable actions and `Keymap::build`, which resolves each screen kind's bindings and its reports from a
`Keybindings`, with nothing calling it yet. Builds [actions.md](../spec/actions.md), Domain and Data (Registry, Ids that
name no action, Fixed keys), and [dispatch.md](../spec/dispatch.md), Domain (the `Keymap`, `Bound`, and `Held` types),
Build, the report texts and order of Reports, and the `dashboard/keymap.rs` and `dashboard/keymap/actions.rs` rows of
Architecture changes. Serves the stable action names and defaults, and the invalid, unknown, extension, and collision
bullets of `product:dashboard-keyboard-control`; `plugin.<name>` ids are ignored under the registered deviation of
`decision:workspace-dashboard/contribution-scope`; a leader that does not parse is a configuration error under
`decision:parallel-workspaces/workspace-configuration/unhandled-reference-failures`; the collision text names the action
that runs under `decision:functional-parity`. `ScreenKind`, `ActionId`, `Notice`, and `Severity` are
`epic:workspace-dashboard/overview`'s.

## Change

- `dashboard/keymap/actions.rs` holds `Action`, `ACTIONS` in the order and with the defaults and labels of actions.md,
  Registry, and `EXTENSION_PREFIX`.
- `ConfigError` gains `Leader { leader, reason: KeySpecError }` with the message of key-specs.md, Domain.
- `Keymap::build` runs dispatch.md, Build, steps 1 to 5: the leader parsed once, `Leader` on failure; the timeout from
  `timeoutlen`, 0 for a value of 0 or below; each action's first override, its default when absent or when the override
  does not parse; per screen kind its Collision reports, then natives, singles, and sequences; the Workspace reports
  ending with the Unknown reports. The reports are held per screen kind in the order of Reports; `ScreenKind::History`
  has no `Bound` and no report.
- The `dashboard/keymap.rs` row of `structure.md` becomes the full row of dispatch.md, Architecture changes, and the
  `dashboard/keymap/actions.rs` row is added.
- The `Keymap` does not yet implement `KeyDispatch`; nothing builds one outside tests, under the `keymap` module's
  allowance of `key-specs`.

## Acceptance

- A unit test of `Keymap::build` over the default `Keybindings` (leader `\`, `timeoutlen` 1000, no bindings): every
  Action resolves to its default, each a native, and no screen kind has a report.
- A unit test: `"workspace.refresh" = "<C-r"` leaves `workspace.refresh` on `r` and gives the workspace one Invalid
  report naming the id, the spec, the `Unclosed` reason, and the default `'r'`; every other action keeps its binding.
- A unit test: `"history.clear" = "x"` and `"nope" = "y"` give two Unknown reports on the workspace in document order
  and none on another screen kind; `"plugin.codediff" = "<leader>d"` gives none and binds nothing.
- A unit test: `"workspace.open_log" = "r"` gives one Collision report on the workspace naming
  `workspace.open_log, workspace.refresh`, the key `r`, and `workspace.refresh` as the action that runs, which stays the
  native of `r`; `"worktree.refresh" = "q"` reports the worktree collision with `worktree.back` and nothing on the
  workspace; two sequences bound to `gd` name the later one in ACTIONS order.
- A unit test: an invalid override whose default then shares a key with another action gives both an Invalid and a
  Collision report, Invalid first.
- A unit test: with `"workspace.jump_next" = "gj"` and `"workspace.refresh" = "j"`, `j` is a single and `g j` a sequence
  of the workspace, and `j` is not among its natives.
- A unit test: a leader of `""`, `"<leader>"`, and `"<foo>"` each make `build` answer `ConfigError::Leader` naming
  `keybindings.leader` and the reason, whether or not any binding uses `<leader>`.
- A unit test: with `leader = ","` and `"workspace.refresh" = "<leader>r"`, `, r` is a Workspace sequence of
  `workspace.refresh` and `\ r` is not; with `leader = "ab"`, `<leader>r` is the three-key sequence `a b r`.
- A unit test: `timeoutlen` of `-5` and `0` give a zero timeout; `250` gives 250 ms.
- A unit test of `ACTIONS`: the ids, screen kinds, defaults, and labels are those of actions.md, Registry, in order, and
  each default parses with the leader `\`.
- `cargo test -p winter-workspace-dev` passes with the new module rows in `structure.md`.
- `cargo dev gate slice` exits 0.

## Out of scope

- Matching keys, the timeout, and posting the reports as notices: `chord-engine`.
- Building the keymap at launch: `session-keymap`.
