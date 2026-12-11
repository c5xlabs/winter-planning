---
name: screens-and-work
external: github:paul-gross/winter#760
depends-on:
  - terminal-port
  - session-state
  - root-spans
---

# The screen seam and the worker pool

Adds the contract every dashboard screen implements and the scoped workers screens start: `Screen`, `ScreenKind`,
`Transition`, and `ActionId` of [runtime.md](../spec/runtime.md), Domain, its `work.rs` block, and Work, with the System
rows of `dashboard.rs` and `dashboard/work.rs` and the workers row of its Architecture changes. Delivers the
bounded-concurrency and no-late-update halves of `engineering:dashboard-work-lifecycle`, and newest-wins, a registered
deviation under `decision:workspace-dashboard/overview/reference-corrections`. Nothing starts work yet.

## Change

- `dashboard.rs` holds `Screen`, `handles` among its methods, `ScreenKind`, and `Transition`; `dashboard/keys.rs` holds
  `ActionId`.
- `dashboard/work.rs` holds `Ticket`, `WorkKind`, `Done`, `Outcome` with `dropped`, whose only variant yet is a
  `#[cfg(test)]` one the `Work` tests return (collection and the detail screens add the real ones), `Work`,
  `WorkerPorts`, and `SESSION`, as the Domain gives them.
- `Work::start` takes the next generation of (screen, kind), sets the cancel flag of the generation it supersedes, and
  runs the task on a scoped thread: `open_root(cx.tracer, root)`, `WorkerPorts` with `tracer: root.tracer()` and
  `cancelled` reading stop or its own flag, the task, the root ended, then the `Done` sent.
- Work's rules: at most two workers of one screen and kind alive, a third start cancelling the latest and held as
  pending, replacing any pending start, and run once the draining worker is joined; `accepts` and `running` as Work
  gives them; every finished handle joined when the loop asks, superseded workers' included, a panic's text kept.
- `structure.md`: the module row of `dashboard/work`; `dashboard/work.rs` joins the places that start scoped workers,
  each joined before the dashboard returns.

## Acceptance

- `workspace:unit-test`: unit tests of `Work` inside a `thread::scope`, with a test screen and tasks the test releases:
  - two starts of (screen, Refresh): the first's `cancelled()` turns true; `accepts` refuses its `Done` and takes the
    second's;
  - `accepts` refuses a `Done` of a screen no longer on the stack, and takes one of `SESSION`;
  - `running` is true from the start until the latest `Done` is sent;
  - with two workers alive, a third start cancels the latest and runs nothing; a fourth replaces it; once the draining
    worker is joined the pending start runs, so no more than two workers of (screen, kind) are ever alive;
  - a task that panics is found at the join with its payload's text, superseded or not, and no library code catches the
    unwind;
  - setting stop turns every worker's `cancelled()` true.
- `workspace:unit-test`: a unit test with a recording tracer: the task's `WorkerPorts.tracer` is the root `start` opened
  with the name it was given, on the worker's thread, and the root ends before the `Done` arrives.
- `workspace:architecture` passes with the new rows.
- `workspace:slice-gate` passes.

## Out of scope

- The loop that drains `Done`s and joins workers: `dashboard-command`. Init work under `SESSION`, `start_mutating`, and
  the agent view's `Outcome`s: `epic:workspace-dashboard/agent-view`.
