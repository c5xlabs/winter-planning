---
name: terminal-port
external: github:paul-gross/winter#757
code:
  - winter-workspace/crates/core/src/process.rs::Invocation
  - winter-workspace/crates/core/src/context.rs::Context
  - winter-workspace/crates/cli/src/main.rs::main
---

# The terminal port and its tty implementation

Adds the port the dashboard draws through and reads keys from, and the binary's implementation of it over `/dev/tty`:
the `dashboard/terminal.rs` block of [runtime.md](../spec/runtime.md), Domain, The binary's terminal, the System rows of
`dashboard/terminal.rs` and `crates/cli/src/terminal.rs`, and the `ratatui-core`, `ratatui-crossterm`, and `crossterm`
rows of its dependency table. Under `decision:workspace-dashboard/terminal-stack`; mouse input is never enabled, a
registered deviation under `decision:workspace-dashboard/keyboard-only`; refusing a process with no terminal is
`decision:functional-parity`'s, as The binary's terminal gives it. Nothing calls the port until `dashboard-command`, so
the `dashboard` module carries a temporary dead-code allowance until then.

## Change

- `crates/core/src/dashboard.rs` declares `terminal` and carries a module-wide `#[allow(dead_code, reason = "...")]`
  naming the dashboard's seams, which land before `dashboard::run` calls them; the Lint attributes section of
  `context/standards/rust.md` of `winter-workspace` gains a paragraph naming that allowance, as it names those of
  `harness` and `scripts`, and when it goes. `crates/core/src/dashboard.rs` declares nothing else yet.
  `dashboard/terminal.rs` holds `Terminal`, `OpenTerminal`, `OpenError`, `TerminalEvent`, `Key`, `KeyCode`, and
  `Modifiers` as Domain gives them, and `PortBackend`, ratatui's `Backend` over a `Terminal`, whose `draw` hands the
  diff ratatui gives it to the port as one `cells` slice.
- `Invocation` and `Context` gain `terminal: &dyn OpenTerminal`; `main.rs` passes a `TtyTerminal`, and the component
  tests' in-process invocation one answering `OpenError::NoTerminal` (runtime.md, Domain).
- `ScriptedTerminal`, in core's test configuration beside `MemoryHost`: a fixed size, a script of (`Key` or `Resize`,
  after a `Duration`), a `next_event` that advances the `MemoryHost` clock it shares by the time it waits, and frames a
  test reads as ratatui `Buffer`s.
- `crates/cli/src/terminal.rs` holds `TtyTerminal` as The binary's terminal gives it: `open` of `/dev/tty` with `ENXIO`
  or `ENOENT` as `OpenError::NoTerminal`, raw mode, the alternate screen, the hidden cursor, the keyboard enhancement
  flag where supported, and bracketed paste; `draw` through `CrosstermBackend`; `next_event` reading each crossterm
  event through a function of that event alone, which answers a `Key`, `Resize`, or nothing: key press and repeat events
  kept, Shift cleared on `BackTab`, Shift folded into a `Char`'s uppercase when it is one character, a paste, a mouse
  event, and every other event nothing, after which the wait continues for what is left of the timeout; `drop` undoing
  each step whatever the one before answered.
- `context/architecture/structure.md`: the module rows of `dashboard` and `dashboard/terminal`, the binary's files
  becoming five with `src/terminal.rs`, the files that read the clock becoming four, and the rows of the three
  dependencies.

## Acceptance

- `workspace:unit-test`: unit tests of `PortBackend` over a `ScriptedTerminal`: drawing a frame twice with one cell
  changed hands the port all cells, then that one cell alone, each as one `draw` call; `size` answers the scripted size.
- `workspace:unit-test`: unit tests of `ScriptedTerminal`: with a key scripted after 2 s, `next_event(100 ms)` answers
  `None` and the `MemoryHost` clock has advanced 100 ms; once the clock reaches 2 s it answers the key; a scripted
  `Resize` answers `Resize`.
- `workspace:executable-test`, which runs the unit tests of `crates/cli`: unit tests in `crates/cli/src/terminal.rs` of
  the function that reads one crossterm event: Shift with `Char('a')` gives `Char('A')` without Shift; `BackTab` with
  Shift gives `BackTab` without it; Ctrl and Shift with `Char('s')` stay as they came; a key release, a paste, and a
  mouse click give nothing; a resize gives `Resize`.
- `workspace:architecture` passes with the new module and dependency rows.
- `workspace:slice-gate` passes.

## Out of scope

- Opening a real terminal, restoring it, refusing a process with none, and the wait continuing past an event it skips:
  no test opens `/dev/tty`, so the `workspace:manual-dashboard` method of `dashboard-command` checks them.
