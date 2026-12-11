---
name: dashboard-command
external: github:paul-gross/winter#771
depends-on:
  - workspace-screen
  - layout-cycle
code:
  - winter-workspace/crates/core/src/process.rs::Invocation
  - winter-workspace/crates/core/src/process.rs::Interrupts
  - winter-workspace/crates/core/src/context.rs::Context
  - winter-workspace/crates/core/src/termination.rs::CommandError
  - winter-workspace/crates/cli/src/main.rs::install_panic_hook
---

# The `dashboard` command and its event loop

Adds `winter dashboard` and the loop that runs its screens: [runtime.md](../spec/runtime.md), The session, with
`HoldPanics`, `DashboardError`, the System row of `commands/dashboard.rs`, and the modules and `rust.md` rows of its
Architecture changes; the `dashboard` row of
[command-surface.md](../../../../delivered/parallel-workspaces/component-runtime/spec/command-surface.md); and the topic
of [workspace-screen.md](../spec/workspace-screen.md), The dashboard topic, which the topic coverage test requires of a
visible command. Delivers the launch bullet of `product:dashboard-freshness` (a malformed configuration ends the
command, as the reference does), its documentation bullet under `decision:workspace-dashboard/freshness-boundary`, the
moving, opening, going back, and quitting of `product:dashboard-layout-navigation`, and the terminal half of
`engineering:dashboard-work-lifecycle`. A worker's panic ending the session is `decision:reference-crashes`'s. The
command is registered here, the first point at which the overview is usable whole.

## Change

- `process.rs`: `HoldPanics`; `Invocation` and `Context` gain `panics`; the contract of `Interrupts::pending` gains that
  a command whose loop outlives every child may read it while deferred, as long as it reads it again after its release.
  `main.rs` implements `HoldPanics` over its panic hook as The binary's terminal, hold, gives it; the component tests'
  in-process invocation passes one that keeps the reports for the test to read.
- `termination.rs`: `DashboardError` and `CommandError::Dashboard`, exit 1.
- `dashboard.rs`: `run`, steps 1 to 8 of The session with `TICK` of 100 ms: deferring interrupts, `session_started`, the
  configuration loaded on the calling thread into `Session.launch` with `DefaultKeys`, the panic hold and the terminal
  opened, the workspace screen pushed, the loop of steps 6a to 6h with the footer of Key dispatch and the open notices
  drawn, Ctrl+C and Ctrl+Q quitting whatever is bound, quitting with every worker joined, then the panic release, the
  replayed diagnostics, the interrupt release, and the ending. `Session.title` is `Winter Dashboard`, with
  `— <source override>` when `--source-override` is set.
- `commands/dashboard.rs` registers `dashboard` with no option; its run calls `dashboard::run`.
- The `dashboard` module's dead-code allowance of `terminal-port` narrows to the items only
  `epic:workspace-dashboard/agent-view` or `epic:workspace-dashboard/keymap` uses, each with its own attribute:
  `WorkKind::Matrix` and `WorkKind::Init`, `ScreenKind::Agents`, the roots `LOAD_AGENT_MATRIX` and `WS_INIT`,
  `Severity::Information` and `Severity::Warning`, and `Cause::Other`, which the agent-view epic removes, and
  `Fed::Action`, which the keymap epic removes; the paragraph of `rust.md` says so.
- `crates/core/topics/dashboard.md` as The dashboard topic gives it.
- `context/verification/matrix.md` of `winter-workspace` gains `workspace:manual-dashboard`, worded with a `**Setup.**`
  and a `**Success.**` as every method is, run on Linux from a real terminal with the built binary started by its path,
  as the matrix requires. Its Setup states the phrases `crates/dev/tests/architecture.rs` requires of the group of
  workspace methods: a fresh temporary directory outside any real workspace, a check that no ancestor holds
  `.winter/config.toml`, work only in a new `workspace/` beneath it, with a `.winter/config.toml` made for this run,
  holding two environments, a standalone, and the tmux provider configured. Its steps and expected results:
  - `dashboard` opens on the workspace screen; resizing the window redraws it; r, t, L, Enter, and q act as the footer
    says, which reads r, L, t, q; M does nothing; q on the workspace screen restores the terminal: the prompt, echo, and
    the cursor are as before.
  - Ctrl+C and Ctrl+Q quit from a detail screen; `kill -INT` of the process from another terminal ends it with exit 130.
  - A commit whose subject holds `ESC ]0;x BEL` shows `^[]0;x^G`, and the window title is unchanged.
  - `winter service up` of an environment shows `●` for it after r; `winter service down` shows `○`.
  - A malformed `.winter/config.toml` at launch exits 1 with the configuration error and the terminal untouched;
    `setsid -w <path of the built binary> dashboard </dev/null` exits 1 with `the dashboard needs a terminal`.
  - Pasting `q` and clicking in the window do nothing.
- `crates/dev/tests/architecture.rs`: `workspace:manual-dashboard` appended to the ordered list of manual method ids,
  and added to the group that must state the fresh-temporary-directory phrases.
- `structure.md`: the rows of `commands/dashboard.rs` and `dashboard`; `rust.md`, Errors: `HoldPanics` in the hook's
  description, a held panic written at release as a `fan_out` worker's is.

## Acceptance

- `workspace:unit-test`: unit tests of `run` over a `ScriptedTerminal`, `SessionFiles`, a scripted `RunPrograms`, and a
  `MemoryHost`:
  - a malformed configuration, and a start outside any workspace, end `Termination::Config` with exit 1, the terminal is
    never opened, and nothing is written before the ending;
  - an `OpenTerminal` answering `NoTerminal` ends `DashboardError::NoTerminal`, exit 1;
  - a script of L, then q, then q draws the workspace screen, then the history screen, then ends `Success` with the
    terminal dropped;
  - Ctrl+C and Ctrl+Q quit from the history screen; an interrupt noted while the loop runs ends `Interrupted`, exit 130,
    after the release;
  - keys fed after a transition reach the new top screen;
  - a task that panics ends `Termination::Internal` with its text, and the held report is written only after the
    terminal is dropped;
  - a `draw` that answers an I/O error ends `DashboardError::Terminal` after every worker is joined;
  - a captured failure's notice is drawn at the bottom right and is gone after 6 s; the footer reads the natives of the
    top screen;
  - a worker's diagnostics are written to stderr after the terminal is dropped, in the order recorded, and nothing is
    written to stdout or stderr before;
  - with `--source-override X` the header reads `Winter Dashboard — X`;
  - no wait of the loop is longer than 100 ms.
- `workspace:executable-test`, which runs the unit tests of `crates/cli`: unit tests in `crates/cli/src/main.rs`: while
  held, a panic on an unarmed thread writes nothing; `release` writes the kept reports in order; a panic on an armed
  thread is stored as before.
- `workspace:unit-test`: the topic tests of `crates/core/src/topics.rs` pass with `dashboard` among the visible
  commands; `workspace:component-test`: a component test of `context dashboard` prints the topic, naming the settings
  read at the next refresh and those read after a restart.
- `workspace:architecture` passes with the new rows and the new method in the matrix.
- `workspace:manual-dashboard`, run once on Linux, gives every stated result, and the run is recorded on the change.
- `workspace:slice-gate` passes.

## Out of scope

- The background export of the session's spans: `session-export`.
- The keymap's `Keymap`, its reports, and its section of the topic: `epic:workspace-dashboard/keymap`.
- The init run's loop hooks and the agent view: `epic:workspace-dashboard/agent-view`.
- An executable test of `dashboard`: a child of the test harness keeps the test's controlling terminal, so the manual
  method covers what needs a real one.
