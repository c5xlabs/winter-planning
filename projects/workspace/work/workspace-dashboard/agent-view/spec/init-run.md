# Init run

The reconciliation run the agent view's `i` starts: the bare `ws init` reconciliation, run once at a time for the whole
session on a worker thread, with every child non-interactive and every event collected rather than drawn; its 60 s
warning, its one report, the failure it records, the reload of every open agent view after it, and quitting while it
runs. The view that starts it is [agent-view.md](./agent-view.md). `Work`, `WorkerPorts`, `SESSION`, the loop steps, and
quitting are [runtime.md](../../overview/spec/runtime.md); the roots are
[session-tracing.md](../../overview/spec/session-tracing.md); `Session.history` is
[error-history.md](../../overview/spec/error-history.md). `bootstrap::reconcile`, its events, and its sink are
[reconciliation.md](../../../../delivered/parallel-workspaces/workspace-bootstrap/spec/reconciliation.md), Running
`ws init` and Events and text. The dashboard rows of the stdin and `GIT_TERMINAL_PROMPT` seams of
[invocation-contract.md](../../../../delivered/agent-ready-operation/executable-extensions/spec/invocation-contract.md),
Seams, are built here. The program port is `crates/core/src/programs.rs` of `winter-workspace`. Reference locations are
paths under `tools/winter-cli/src/winter_cli/` of the `winter-dev` repository at `6c2eca0`; "TUI" is `modules/tui/` and
"AM" is `modules/tui/screens/agent_matrix/`. Message wording follows the reference.

## Domain

```rust
// crates/core/src/dashboard/agents/init.rs — decision:workspace-dashboard/agent-view/action-concurrency
pub(crate) const SLOW_RUN: Duration = Duration::from_secs(60);   // reference: AM/screen.py:59 WS_INIT_TIMEOUT_SECONDS

/// Session.init: the session's one gate on mutating work. Read and changed on the event loop's thread alone, so
/// the check and the start of a run are one step. reference: TUI ws_init_runner.py:117-141
pub(crate) struct InitRun { running: Option<Running>, finished: u64 }
struct Running { started: Duration, warned: bool }   // started: session clock, monotonic
impl InitRun {
    pub(crate) fn is_running(&self) -> bool;
    /// How many runs have ended and been reported this session; an agent view reloads when it changes.
    pub(crate) fn finished(&self) -> u64;
}

/// Outcome::Init: how one run ended. engineering:dashboard-action-authority
pub(crate) enum InitEnd { Complete, Failed { message: String } }

/// The program port of a run. Forwards every call to the inner port with stdin forced to Stdin::Null and
/// ("GIT_TERMINAL_PROMPT", "0") laid last over call.env, so it wins over any value the call or the invocation's
/// environment holds; call.remove, timeout, group, and interrupts pass through. run, stream, and stream_until are
/// forwarded with the changed Call; pacing and has_controlling_terminal answer as the inner port does.
/// engineering:dashboard-init-isolation; invocation-contract.md, Seams, the two dashboard rows
pub(crate) struct NonInteractive<'p>(pub &'p dyn RunPrograms);
impl RunPrograms for NonInteractive<'_> { /* as above */ }
```

## Interfaces

### Starting a run

```text
# reference: AM/screen.py:188-202; product:dashboard-deliberate-actions
agent_matrix.ws_init on any agent view, at now:
  session.init.is_running()
      -> notify Warning, title "ws init", "winter ws init is still running", 5 s; nothing else
         # a second press, and a press on a view opened while the run goes on, start nothing
  else
      session.init.running := Some { started: now, warned: false }
      notify Information, title "ws init", "Running winter ws init…", 5 s
      work.start_mutating(SESSION, WorkKind::Init, roots::WS_INIT, task)
# nothing else starts a run: opening, refreshing, reloading, and polling never reach start_mutating
```

### The run

```text
# reference: AM/screen.py:204-217, TUI ws_init_runner.py:83-141, container.py:136-177
# engineering:dashboard-action-authority, engineering:dashboard-init-isolation, engineering:dashboard-session-tracing
task(ports: &MutatingPorts, diagnostics), on the worker's thread; ports.read.tracer is the WS_INIT root's
(Runtime seams), so the run's git and child-process spans nest under it:
  programs := NonInteractive(ports.read.programs)
  run_ports := Ports { files: ports.read.files, writer: ports.writer, programs: &programs, tracer: ports.read.tracer }
  errors := []
  sink := |event, _| {
            TargetCompleted { target, success: false } -> errors += "<target> failed"
            RepoError { repo, error }                    -> errors += "[<repo>] <error>"
            every other event                            -> dropped
            Ok(())                                       # the sink never refuses, so a run is never Stopped
          }
  end := bootstrap::reconcile(&run_ports, ports.read.env, ports.homes, diagnostics, ports.read.start, &mut sink)
  Outcome::Init by end:
    Ok(Completed { success: true })      -> Complete
    Ok(Completed { success: false })     -> Failed { errors joined by "; ", or "winter ws init failed" when none }
    Ok(Stopped(_))                       -> Failed { "winter ws init failed" }
    Err(InitError::Config(e))            -> Failed { e's text }
    Err(InitError::Internal(e))          -> Failed { e's text }
  # the root is never marked failed (session-tracing.md): the reference catches the failure inside its root
# `diagnostics` is dropped with the Done at runtime.md, step 6a; the run reads ports.read.cancelled nowhere and
# runs to its end (Quitting during a run)
```

```text
# engineering:dashboard-action-authority, product:dashboard-deliberate-actions
same run      the bare `ws init` of commands/ws/init.rs: bootstrap::reconcile with the invocation's cwd as start, its
              environment snapshot, and its homes; only the program port differs, by NonInteractive
configuration reconcile loads it when the run starts, so a run uses what is on disk then, never what the dashboard
              launched with; one that no longer loads is InitError::Config: nothing is written, the run is Failed
              and reported
refusals      every check and refusal of reconciliation.md applies unchanged; each RepoError event is carried by the
              report, naming its repository; a failure reconcile reports only through its target's TargetCompleted,
              as a retraction's (harness/init_steps.rs), is carried as "<target> failed", as the bare ws init
              reports it; the session-wide gate is added and replaces none
```

What reaches the terminal (`engineering:dashboard-init-isolation`):

```text
events          collected by the sink; only the two failure shapes are kept, for the report; none is drawn
child output    every child's stdout and stderr are captured or streamed to the port's caller (programs.rs, run,
                stream, stream_until); no call of the port gives a child the terminal for output
child stdin     /dev/null for every child, a hook, a setup command, a nested workspace's `winter`, and every git call
                among them: a read sees end of file
git prompts     GIT_TERMINAL_PROMPT=0 in every child's environment, clone included, so git fails a credential prompt
                at once; a nested `winter` passes it to its own children
diagnostics     the run's log records and notices go to its Diagnostics, dropped at runtime.md, step 6a
not covered     a program that opens /dev/tty itself, such as ssh asking for a passphrase or a host key, can still
                prompt on the terminal and stall the run (decision:workspace-dashboard/agent-view/action-concurrency)
```

### While it runs

```text
# reference: AM/screen.py:197,219-225; product:dashboard-deliberate-actions
init::tick(now, session), at runtime.md, step 6d, whatever screen is on top:
  running Some { started, warned: false } and now - started >= SLOW_RUN
      -> notify Warning, title "ws init", "winter ws init is still running after 60s; continuing in the background",
         8 s; warned := true
  # once per run; the run is neither stopped nor reported by it, and i stays refused until the run ends
```

### When it ends

```text
# reference: AM/screen.py:227-243; product:dashboard-deliberate-actions, product:dashboard-error-history
init::finish(end, session), at runtime.md, step 6a, for the accepted Done of the run, whatever screen is on top or
whether the view that started it is still open:
  session.init.running := None; session.init.finished += 1
  Complete            -> notify Information, title "ws init", "winter ws init complete", 5 s
  Failed { message }  -> record(session, Failure { location: "AgentMatrixScreen.ws_init", repository: None,
                         cause: Cause::Other(message), title: "ws init failed" }), which stamps the fingerprint's
                         last notification without notifying (error-history.md, Capture; reference: TUI
                         error_log.py:73-79), so a "config error" capture within 30 s raises none; then notify Error,
                         title "ws init failed", safe(message) + "\nSee the Log tab", 8 s, for every failed run
  # reported once: one Done per run, consumed here
```

### After a run

```text
# reference: AM/screen.py:241-243; product:dashboard-agent-inspection
each agent view's on_tick: session.init.finished() != seen_runs -> seen_runs := it; start a load (agent-view.md,
Load), which keeps the focused table and row
# a view open when the run ended reloads, the one that started it or one opened while it ran; a view opened after
# it ended took seen_runs at open and does not reload twice. A load started during the run is superseded by this one
```

### Quitting during a run

```text
# runtime.md, The session, steps 7 and 8
q on the workspace screen, Ctrl+C, Ctrl+Q, or an interrupt while running is Some
  the terminal is restored at once; the scope joins the run's thread when reconcile returns, writing nothing while
  it waits; its Done is never received, so nothing is notified, recorded, or reloaded; its WS_INIT root ends with it
  and goes in the final batch (session-tracing.md, finish)
  a Ctrl+C typed during the wait reaches the run's children in the terminal's foreground group, which end by it;
  reconcile goes on with what is left and returns; the session then ends Termination::Interrupted, exit 130
q on an agent view while running is Some
  pops the view only; the run goes on and is reported by When it ends
```

Registered deviation, `decision:workspace-dashboard/agent-view/action-concurrency`: the reference starts the run on a
daemon thread and abandons it when the dashboard exits (AM/screen.py:198-202); the binary waits for it to finish. The
reference already waits for its refresh and detail threads (TUI app.py:41-52 cancels them; the interpreter joins the
executor's threads at exit). This is the one registration of the deviation; runtime.md links here.

### Runtime seams

What this epic adds to runtime.md's Work and Session; runtime.md's loop calls init::finish (step 6a) and init::tick
(step 6d), and its accepts takes a (SESSION, Init) ticket whatever the stack holds.

```rust
// crates/core/src/dashboard/work.rs — engineering:dashboard-init-isolation, product:dashboard-deliberate-actions
/// The ports of work that may write: only Starting a run calls start_mutating, so a load, a refresh, or a poll
/// holds no WriteFiles.
pub(crate) struct MutatingPorts<'p> { pub read: WorkerPorts<'p>, pub writer: &'p dyn WriteFiles,
    pub homes: &'p Homes }
impl Work<'_, '_> {
    /// Work holds cx.file_writer and cx.homes, reached only here.
    /// As Work::start: opens `root` on the worker's thread with session-tracing.md's open_root(tracer, root),
    /// builds MutatingPorts whose read.tracer is root.tracer(), runs `task`, ends the root, then sends Done.
    pub(crate) fn start_mutating(&mut self, screen: u64, kind: WorkKind, root: &'static str,
        task: impl FnOnce(&MutatingPorts<'_>, &mut Diagnostics<'_>) -> Outcome + Send);
}

// crates/core/src/dashboard.rs
pub(crate) struct Session { /* as runtime.md, and: */ pub init: InitRun }
// Outcome gains Matrix(Result<Tables, ConfigError>) (agent-view.md) and Init(InitEnd).
```
