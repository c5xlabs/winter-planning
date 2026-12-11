---
name: init-run
external: github:paul-gross/winter#784
depends-on:
  - agent-view-screen
  - agent-view-focus
  - epic:parallel-workspaces/workspace-bootstrap
---

# `i` runs the bare `ws init` once for the session and reports how it ended

Adds the reconciliation run of the agent view: the program port its children run under, the one way dashboard work
reaches a writer, the session-wide gate, the run on a worker, its start notice and 60 s warning, its one report and
failure record, the reload of every open agent view after it, and quitting while it runs. Builds
[init-run.md](../spec/init-run.md) whole: Domain, Starting a run, The run, What reaches the terminal, While it runs,
When it ends, After a run, Quitting during a run, and Runtime seams, with the calls of steps 6a and 6d of
[runtime.md](../../overview/spec/runtime.md), The session; the `seen_runs` field and the post-run load of
[agent-view.md](../spec/agent-view.md), Domain and Load; and its `agent_matrix.ws_init` row of Actions. The dashboard
rows of the stdin and `GIT_TERMINAL_PROMPT` seams of
[invocation-contract.md](../../../../delivered/agent-ready-operation/executable-extensions/spec/invocation-contract.md),
Seams, are built here. Delivers `product:dashboard-deliberate-actions` but its never-mutates bullet's opening and
refreshing half, `engineering:dashboard-init-isolation`, `engineering:dashboard-action-authority`, and the `WS_INIT`
root of `engineering:dashboard-session-tracing`. Quitting waits for the run, a registered deviation under
`decision:workspace-dashboard/agent-view/action-concurrency`, which also leaves a program that opens the terminal itself
outside the promise. `NonInteractive` is crate-private, so its checks are unit tests over a recording port; that the OS
port reads end of file under `Stdin::Null` and lays `env` after `remove` is already held by the component tests
`denied_stdin_inheritance_reads_eof` and `shell_environment_removals_precede_overlays_and_do_not_change_the_snapshot` in
`crates/core/tests/programs.rs`.

## Change

- `crates/core/src/dashboard/agents/init.rs`, declared by `dashboard/agents.rs`, holds `NonInteractive` and its
  `RunPrograms` impl: `run`, `stream`, and `stream_until` forward with `stdin` forced to `Stdin::Null` and
  `("GIT_TERMINAL_PROMPT", "0")` laid last over `call.env`; `remove`, `timeout`, `group`, and `interrupts` pass through;
  `pacing` and `has_controlling_terminal` answer as the inner port does.
- `dashboard/work.rs` holds `MutatingPorts { read, writer, homes }`; `Work` holds `cx.file_writer` and `cx.homes`,
  reached only by `Work::start_mutating(screen, kind, root, task)`, which does what `Work::start` does with these ports.
  `Work::start` and `WorkerPorts` are unchanged.
- `init.rs` holds `SLOW_RUN`, `InitRun`, `InitEnd`, `init::tick`, and `init::finish`; `Session` gains `init: InitRun`
  and `Outcome` gains `Init(InitEnd)`. `dashboard::run` calls `init::finish` for an accepted `(SESSION, Init)` Done at
  step 6a and `init::tick` at step 6d.
- `AgentView::handles` answers true for `agent_matrix.ws_init` too, so the footer shows `i ws init`. The action, default
  key `i`: while a run is in flight, a Warning "winter ws init is still running" and nothing else; otherwise `running`
  is set, an Information "Running winter ws init…" shows, and
  `work.start_mutating(SESSION, WorkKind::Init, roots::WS_INIT, task)` starts the run.
- The task calls `bootstrap::reconcile` with `Ports` over `NonInteractive`, the invocation's environment, homes, and
  working directory, and the worker's `Diagnostics`; its sink keeps `"<target> failed"` and `"[<repo>] <error>"` and
  drops every other event; the end maps to `Complete` or `Failed` as The run gives. Nothing it collects is drawn, and
  its diagnostics are dropped at step 6a.
- `init::tick` warns once, at 60 s, "winter ws init is still running after 60s; continuing in the background", 8 s.
- `init::finish` clears `running`, counts the run, and notifies "winter ws init complete", or records the failure at
  `AgentMatrixScreen.ws_init` and notifies "ws init failed" with `safe(message)` and "\nSee the Log tab", 8 s.
- `AgentView` gains `seen_runs`, set by `open` from `session.init.finished()`; its `on_tick` starts a load when the two
  differ.
- `context/architecture/structure.md` gains the `dashboard/agents/init.rs` row, which may call `bootstrap`, `ports`, the
  dashboard modules, process's `ProcessEnv` and `Homes`, and the program port's types.
- The last code slice of this epic: it removes the temporary `#[allow(dead_code)]` allowance that
  `epic:workspace-dashboard/overview` leaves on `dashboard` for the agent view's items (`WorkKind::Matrix` and `Init`,
  `roots::LOAD_AGENT_MATRIX` and `roots::WS_INIT`, `ScreenKind::Agents`, `Severity::Information`, `Severity::Warning`,
  and `Cause::Other`), and the agent view's items from the paragraph of `context/standards/rust.md` that registers it,
  removing the paragraph itself only when it names no other allowance.

## Acceptance

- `workspace:unit-test`: unit tests of `NonInteractive` over a recording `RunPrograms`: for each of `run`, `stream`, and
  `stream_until`, the inner call carries `Stdin::Null` and `("GIT_TERMINAL_PROMPT", "0")` last in `env`, also when the
  call passes `Stdin::Inherit`, sets the variable to `1`, or names it in `remove`; `remove`, `timeout`, `group`,
  `interrupts`, and the call's other `env` pairs reach the inner port unchanged; `pacing` and `has_controlling_terminal`
  answer the inner port's values.
- `workspace:unit-test`: unit tests of `start_mutating` over in-memory ports and a recording tracer: the task's `writer`
  and `homes` are the session's; its `read.tracer` opens operations under a root of the given name; the `Done` carries
  the outcome, the next generation, and the task's diagnostics.
- `workspace:unit-test`: unit tests of the session over a ScriptedTerminal, `SessionFiles` of
  `epic:workspace-dashboard/overview` as both file ports, which the test edits mid-session and which the next load reads
  the run's writes from, holding a workspace whose agent `rev` has no copies, a scripted `RunPrograms`, and a
  `MemoryHost` whose clock the test advances:
  - the agent view's footer reads q Back, r Refresh, i ws init;
  - `i` shows "Running winter ws init…"; after the run, "winter ws init complete" shows once, the view reloads with no
    `[missing]` marker, and the history is empty;
  - a second `i`, and `i` on a view closed and reopened during the run, each show "winter ws init is still running" and
    start nothing: the scripted port sees one run's calls, one completion notice shows, and the reopened view reloads
    once after the run and keeps its focused table and row;
  - with a setup command the scripted port holds until the test advances the clock past 60 s: the still-running warning
    shows once, the run continues and is then reported complete;
  - a clone the scripted port fails, and a standalone checkout the bare `ws init` refuses, each give a failure notice
    naming `[<repo>]` and `<target> failed` as the bare `ws init` reports them, and one history entry at
    `AgentMatrixScreen.ws_init`; a "config error" capture within 30 s after it raises no notification; a repository
    error holding ESC is drawn as `^[`;
  - with `.winter/config.toml` made malformed after the dashboard opened, `i` fails, the notice and the history entry
    carry the configuration error, and the writer records no write;
  - a setup command whose scripted output is many lines: no frame holds any of them; a run whose reconciliation writes a
    WARNING record and a notice to its `Diagnostics` leaves the session's stderr empty after the session ends;
  - every call the scripted port receives during a run has `Stdin::Null` and `GIT_TERMINAL_PROMPT=0`;
  - `i`, then `q` on the agent view, then the run ends: the completion notice shows on the workspace screen; `i`, then
    Quit while the run is in flight: the ScriptedTerminal is dropped before the run's last call, the session returns
    only after it, and no notice or history entry of the run is made;
  - with a recording tracer, the run's git operations nest under one `dashboard ws init` root.
- `workspace:slice-gate` passes, with no dead-code allowance left on `dashboard`.

## Out of scope

- A Ctrl+C typed during the quit wait, and a real terminal: `guidance-and-manual-check`.
