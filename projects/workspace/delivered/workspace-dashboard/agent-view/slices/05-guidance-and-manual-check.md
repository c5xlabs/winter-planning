---
name: guidance-and-manual-check
external: github:paul-gross/winter#785
depends-on:
  - agent-view-focus
  - init-run
---

# The agent view in the dashboard topic, and its real-terminal check

Adds the agent view's section of the dashboard topic, so an engineer or agent reading `context dashboard` learns what
the view shows and what `i` does before pressing it, and extends `workspace:manual-dashboard` with the agent view's
checks that only a real terminal observes: a run's output and prompts kept off the screen, and quitting during a run, a
Ctrl+C typed while the binary waits included, which no test may send. Builds [agent-view.md](../spec/agent-view.md), The
dashboard topic. Delivers the documentation of `product:dashboard-agent-inspection` and
`product:dashboard-deliberate-actions`, and the real-terminal evidence of `engineering:dashboard-init-isolation` and of
the quitting bullet of `product:dashboard-deliberate-actions`, under
`decision:workspace-dashboard/agent-view/action-concurrency`.

## Change

- `crates/core/topics/dashboard.md` gains the agent view's section as agent-view.md, The dashboard topic, states it.
- `context/verification/matrix.md` of `winter-workspace` extends `workspace:manual-dashboard`, which
  `epic:workspace-dashboard/overview` adds, with the agent view's steps, run in a scratch workspace with an extension
  holding one agent and a project whose setup command reads stdin, prints lines, then sleeps 20 s. Its steps and
  expected results:
  - `M` shows the three tables, the legend, and `[missing]` on each agent cell; the cells equal `winter agents`.
  - `i` shows "Running winter ws init…"; no line of the setup command appears, the screen stays drawn and keys still
    move the cursor; the run ends with "winter ws init complete" and the markers gone.
  - `i`, then `q` and `q` while the setup command sleeps: the shell's terminal is restored at once, the binary exits
    when the run ends, and nothing is printed about the run.
  - `i`, then `q` and `q`, then Ctrl+C during the wait: the setup command ends, the binary exits 130, and the terminal
    is in its normal mode.
- No production code changes.

## Acceptance

- `workspace:component-test`: `context dashboard` prints the agent view's section, naming `M`, `r`, `i`, and `q`, the
  non-interactive run, and that quitting waits for a run.
- `workspace:unit-test`: the topic tests of `crates/core/src/topics.rs` pass: every `winter-workspace` code span of the
  topic parses to a command the build holds.
- `workspace:manual-dashboard`'s agent-view steps, run once on Linux in a real terminal, give every stated result, and
  the run is recorded on the change.
- `workspace:architecture`: `cargo test -p winter-workspace-dev` passes the context-tree rules with the extended method.
- `workspace:slice-gate` passes.
