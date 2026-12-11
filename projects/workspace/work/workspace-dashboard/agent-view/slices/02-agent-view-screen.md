---
name: agent-view-screen
external: github:paul-gross/winter#782
depends-on:
  - agent-cells
  - epic:workspace-dashboard/overview
---

# The agent view: open, load, draw, and a failed load

Adds the agent view the workspace screen's `M` pushes: each open and `r` re-read the configuration and the copies on a
worker, and the view draws the three tables, the unmatched-override line, and the legend, or a failed load's error.
Builds [agent-view.md](../spec/agent-view.md), System (the `dashboard/agents.rs` rows), the `AgentView` block of Domain
but its focus, scroll, and run fields, Load, Drawing, the `agent_matrix.refresh` row of Actions, and the `q` of Focus
and keys. Delivers the agreement, reopen-and-refresh, and load-failure bullets of `product:dashboard-agent-inspection`,
the opening and refreshing half of the never-mutates bullet of `product:dashboard-deliberate-actions`, the agent view's
part of `engineering:dashboard-observation-consistency`, and its `LOAD_AGENT_MATRIX` root of
`engineering:dashboard-session-tracing`.

## Change

- `crates/core/src/dashboard/agents.rs` holds `AgentView` with `id`, `tables`, and `error`;
  `AgentView::open(session, work)` draws a fresh id and starts the first load. `kind` is `ScreenKind::Agents`;
  `own_footer` is `[("q", "Back")]`; `on_key` and `takes` cover `q` alone, which pops the view. `handles` answers true
  for `agent_matrix.refresh` alone, so the footer shows no `i` and `i` runs nothing until `init-run` (runtime.md, Screen
  and Key dispatch, footer).
- `agent_cells::Tables` gains `unmatched`: the agent of each `agent_overrides` entry whose `matches_installed` is false,
  in `agent_overrides` order, as agent-view.md, Domain and Interfaces, `agent_cells`, give it. The command keeps
  `report_unmatched` on `&Matrix`.
- The load: `work.start(id, WorkKind::Matrix, roots::LOAD_AGENT_MATRIX, task)`, the task returning at once when
  cancelled, else `matrix::build(ports.files, ports.start, diagnostics)` then `agent_cells::on_disk` and `tables`, as
  `Outcome::Matrix`. `agent_matrix.refresh`, default key `r`, starts a load; a newer load supersedes an older one.
- `on_done` Ok clears the error and takes the new `Tables`; Err keeps the tables, sets the error, and captures the
  failure at location `AgentMatrixScreen.open`, title `config error`. A dropped Err is recorded through
  `Outcome::dropped` without a notice; a dropped Ok leaves nothing.
- Drawing as agent-view.md, Drawing, gives it: the header, the error lines split at line feeds, the three titled tables
  with their columns, widths, truncation, and styles, the unmatched line, the legend, the footer; every string through
  `safe`. No cursor row is drawn and the body is drawn from its first line until `agent-view-focus`.
- The workspace screen handles `workspace.open_agent_matrix`, which returns `Transition::Push(AgentView::open(..))`, so
  its footer shows `M Agent matrix` from this slice on. The workspace-screen unit tests of
  `epic:workspace-dashboard/overview` that expect M to change nothing now expect M to push the agent view and a footer
  of r, L, t, M, q; the step of `workspace:manual-dashboard` in `context/verification/matrix.md` that reads "M does
  nothing" now reads "footer r, L, t, M, q; M opens the agent view".
- `context/architecture/structure.md` gains the `dashboard/agents.rs` row, which may call `agent_models::matrix`,
  `agent_cells`, and the dashboard modules.

## Acceptance

`workspace:unit-test`: a unit test of `tables` over a fixture `Matrix`: `unmatched` lists the agents of every override
with `matches_installed` false, in `agent_overrides` order.

`workspace:unit-test`: unit tests of the session over a ScriptedTerminal, `SessionFiles` of
`epic:workspace-dashboard/overview`, which the test edits mid-session and whose read gate it releases, holding a
workspace with an extension `kit` whose agent `rev` has no copies, a `[model_tiers]` remap in the local file, and an
override naming no agent, a scripted `RunPrograms`, and a `MemoryHost`:

- after `M`, the frame shows "Code defaults", "Global overrides", and "Effective matrix" with the cells, `[missing]`
  markers included, that `agent_cells::tables` gives over the same files, which `winter agents` prints; the yellow line
  "Overrides matching no installed agent: <name>"; and the legend. The agent view's footer reads q Back and r Refresh,
  with no `i`; the workspace screen's footer shows M Agent matrix;
- `i` on the agent view changes nothing: no notice, no work started, no file written;
- with the local file edited and one copy written after the first open, `r` shows the edited value and that cell without
  `[missing]`; `q` then `M` shows them too;
- with `.winter/config.toml` made malformed, `M` shows the red "config error:" line with the error's lines on rows of
  their own, the history holds one entry at `AgentMatrixScreen.open`, one "config error" notification shows, and `q`
  returns to the workspace screen with its state unchanged; making the file good and pressing `r` hides the error and
  shows the tables;
- with `.winter/config.toml` malformed and the read gate held, `q` before the load ends leaves one history entry at
  `AgentMatrixScreen.open` and no notification; with it good, `q` before the load ends leaves no entry;
- with the read gate held, `r` is pressed twice before the first load ends; the test releases the superseded load's
  reads, then edits the local file to give a tier a new model and releases the newest load's: the view draws the new
  model, never the superseded load's `Tables`;
- no file changes across opening and refreshing the view, and the scripted `RunPrograms` records no call;
- with a recording tracer, each open and each `r` gives one `dashboard load agent matrix` root.

`workspace:unit-test`: a unit test of drawing: a cell wider than its column ends in `…` within its width; an agent name
holding ESC is drawn as `^[`.

- `workspace:slice-gate` passes.

## Out of scope

- Focus, the cursor row, and moving among and within the tables: `agent-view-focus`.
- The `i` action and the reload after a run: `init-run`.
