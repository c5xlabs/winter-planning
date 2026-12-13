---
name: keymap-topic-and-manual-check
external: github:paul-gross/winter#779
depends-on:
  - session-keymap
  - epic:workspace-dashboard/overview
---

# The keymap section of the dashboard topic, and the real-terminal keymap check

Adds the Keybindings section of `crates/core/topics/dashboard.md`, which [actions.md](../spec/actions.md), The keymap
topic, owns and the `keymap` line of the overview's The dashboard topic reserves, so an engineer or agent learns the
action names, the grammar, and what happens to a binding that cannot work. Extends `workspace:manual-dashboard`, the
manual method `epic:workspace-dashboard/overview` adds to `context/verification/matrix.md`, with the keymap steps no
test can observe: the keys a real terminal delivers, legacy and kitty-capable, as [key-specs.md](../spec/key-specs.md),
Matching, states. Delivers the "documented name" of `product:dashboard-keyboard-control` and its restart-only bullet as
stated to the user, under `decision:workspace-dashboard/freshness-boundary`.

## Change

- `crates/core/topics/dashboard.md` gains a Keybindings section stating what actions.md, The keymap topic, lists: every
  Action's id, screen, default, and label; `plugin.<name>` ids ignored without a report; `leader` and `timeoutlen` with
  their defaults, `[keybindings.bindings]`, the local file replacing the shared bindings table whole, and that a change
  takes effect after a restart; the grammar summary and the timeout of a complete binding that starts a longer sequence;
  the fixed keys; and the reports, a leader that does not parse ending the command with exit 1.
- `workspace:manual-dashboard` gains a keymap part, run once in a kitty-capable terminal and once in a legacy terminal,
  in a scratch workspace whose `[keybindings.bindings]` holds `"workspace.open_log" = "<leader>l"`,
  `"workspace.refresh" = "<S-A-r>"`, `"workspace.cycle_layout" = "<C-i>"`, and `"nope" = "y"`. Its steps and expected
  results:
  - on opening, a notice titled `keybindings` names `nope`; `\` then `l` opens the failure history, and `q` returns;
  - Alt+Shift+R refreshes;
  - Ctrl+I cycles the layout in the kitty-capable terminal and does nothing as a binding in the legacy one, where it is
    Tab;
  - Ctrl+C quits and the terminal is restored.
- No production code changes.

## Acceptance

- A unit test: every Action id of `ACTIONS` and its default key spec appear in the topic's Keybindings section.
- The topic tests of `crates/core/src/topics.rs` pass: every reference resolves and every `winter-workspace` code span
  of the topic parses to a command the build holds.
- `workspace:manual-dashboard`'s keymap part, run in both terminals, gives every stated result, and the run is recorded
  on the change.
- `cargo test -p winter-workspace-dev` passes the context-tree rules with the extended method.
- `cargo dev gate full` exits 0.

## Out of scope

- The rest of the dashboard topic and the `workspace:manual-dashboard` method itself:
  `epic:workspace-dashboard/overview`.
