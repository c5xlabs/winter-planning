# Agent view

The dashboard's agent view: what one load reads, the three tables, the unmatched-override line and the legend it draws,
its focus and keys, and how a failed load is shown and kept. The reconciliation run that `i` starts, and the reload
every open view makes after it, are [init-run.md](./init-run.md). The event loop, `Screen`, `Session`, `Work`,
`WorkerPorts`, `safe`, and the footer are [runtime.md](../../overview/spec/runtime.md); the roots are
[session-tracing.md](../../overview/spec/session-tracing.md); `Session.history` and its capture are
[error-history.md](../../overview/spec/error-history.md); the workspace screen that opens this view is
[workspace-screen.md](../../overview/spec/workspace-screen.md); the keymap's list of the keys a screen takes is
[actions.md](../../keymap/spec/actions.md). `matrix::build` and the human table of `winter agents` are
[agents-command.md](../../../../delivered/agent-ready-operation/agent-model-resolution/spec/agents-command.md); the copy
state is [drift.md](../../../../delivered/agent-ready-operation/harness-projection/spec/drift.md), Installed copies and
Copy state in `winter agents`. Reference locations are paths under `tools/winter-cli/src/winter_cli/` of the
`winter-dev` repository at `6c2eca0`; "AM" is `modules/tui/screens/agent_matrix/`; "Textual" is Textual 8.2.4, the
reference's locked version.

## System

```text
# product:dashboard-agent-inspection, engineering:dashboard-observation-consistency
crates/core/src/agent_cells.rs        the rows, cell segments, legend, and copy states that `winter agents` and the
                                      agent view both render; may call agent_models and harness::copies; writes
                                      nothing
crates/core/src/commands/agents.rs    its human text and its copy states come from agent_cells (Interfaces,
                                      `winter agents` over agent_cells); --json is unchanged
crates/core/src/dashboard/agents.rs   AgentView: the Screen of ScreenKind::Agents; its load task; drawing; focus
crates/core/src/dashboard/agents/init.rs   init-run.md
```

Architecture changes, rows of the module table of `context/architecture/structure.md` of `winter-workspace`:

```text
agent_cells.rs                  rows, cells, legend, and copy states; may call agent_models and harness::copies
commands/agents.rs              gains the edge to agent_cells
dashboard/agents.rs             AgentView; may call agent_models::matrix, agent_cells, and the dashboard modules
dashboard/agents/init.rs        the init run, InitRun, NonInteractive; may call bootstrap, ports, the dashboard
                                modules, process's ProcessEnv and Homes, and the program port's types
                                (programs::{RunPrograms, Call, Stdin, Finished, Exit, StreamError, Ended, Pacing})
```

`agent_cells` names no dashboard or ratatui type. The view resolves nothing: every value it draws comes from one
`matrix::build` and one `agent_cells::on_disk` over that matrix, the calls `winter agents` makes.

## Domain

```rust
// crates/core/src/agent_cells.rs — engineering:dashboard-observation-consistency
// reference: modules/agents/cell_text.py:16-57, modules/agents/models.py:25-41
pub(crate) enum CellStyle { Dim, Cyan, White, Green, Yellow, Red }
pub(crate) struct Segment { pub text: String, pub style: CellStyle }
pub(crate) type Cell = Vec<Segment>;                   // empty: a blank cell
pub(crate) struct Row { pub first: String, pub middle: String, pub harnesses: [Cell; 3] }   // claude, codex, opencode
pub(crate) struct Tables {
    pub code_defaults: Vec<Row>,      // the four built-in tiers; middle ""
    pub global_overrides: Vec<Row>,   // every tier label; middle ""
    pub effective: Vec<Row>,          // one row per (extension, agent); first the agent, middle the extension
    pub unmatched: Vec<String>,       // each override agent with matches_installed false, in agent_overrides order
}
/// The legend, in this order, each label in its style; two spaces between labels.
pub(crate) const LEGEND: [(&str, CellStyle); 5] = [("Code Default", CellStyle::Dim),
    ("Global Override", CellStyle::Cyan), ("Agent Definition", CellStyle::White),
    ("Agent Override", CellStyle::Green), ("Inherited", CellStyle::Dim)];

/// Each agents entry's copy state, index for index, by drift.md's Copy state in `winter agents`. This epic moves
/// that computation out of the command node, where drift.md places it, into this function, which the node calls.
pub(crate) fn on_disk(files: &dyn ReadFiles, matrix: &Matrix) -> Vec<Option<CopyStatus>>;
pub(crate) fn tables(matrix: &Matrix, on_disk: &[Option<CopyStatus>]) -> Tables;
```

```rust
// crates/core/src/dashboard/agents.rs — product:dashboard-agent-inspection
pub(crate) struct AgentView {
    id: u64,                       // Screen::id (runtime.md, Work)
    tables: Option<Tables>,        // None until a load succeeds; a failed load keeps what is here
    error: Option<String>,         // the failed load's ConfigError text; None after a load succeeds
    focus: Focus,                  // Body until the first successful load
    rows: [usize; 3],              // each table's cursor row, by TableId
    offset: [u16; 3],              // each table's horizontal scroll, in columns
    scroll: [u16; 3],              // each table's first drawn row
    top: u16,                      // the body's first drawn line
    seen_runs: u64,                // init-run.md: session.init.finished() when this view last started a load
}
/// The focus chain, in Tab order: Body, then the tables in TableId order. reference: Textual screen.py:270-274,
/// containers.py:32-58 (the body, a focusable VerticalScroll, AM/screen.py:161)
pub(crate) enum Focus { Body, Table(TableId) }
pub(crate) enum TableId { CodeDefaults, GlobalOverrides, Effective }
impl AgentView {
    /// Built by the workspace screen's `workspace.open_agent_matrix` action, which returns Transition::Push of it.
    /// Draws a fresh id, sets seen_runs := session.init.finished(), and starts the first load.
    pub(crate) fn open(session: &Session, work: &mut Work<'_, '_>) -> Box<dyn Screen>;
}
// Screen::kind -> ScreenKind::Agents; Outcome::Matrix(Result<Tables, ConfigError>) for WorkKind::Matrix.
```

## Interfaces

### `agent_cells`

```text
# reference: modules/agents/cell_text.py:16-57, modules/agents/matrix_reporter.py:49-133; the rules of today's
# commands/agents.rs text(), moved here unchanged; styles are agents-command.md's, which says they are not contract
style of a layer   ModelLayer CodeDefault Dim, TierOverride Cyan, HarnessBlock White, AgentOverride Green;
                   EffortLayer HarnessBlock White, AgentOverride Green, Inherited Dim

code_defaults      for label in BUILT_IN_TIERS order (fable, opus, sonnet, haiku): first label; per harness the
                   matrix.tiers entry (label, vendor), its cell's code_default as one Dim segment; blank when absent,
                   which no built-in tier is
global_overrides   every label of matrix.tiers, sorted by bytes; per harness:
                     cell None   "-" Yellow
                     cell Some   effective in its layer's style, then "  (<source file>)" Yellow when tier_override is
                                 set; <source file> "config.toml" | "config.local.toml"
effective          the agents entries grouped by (extension, agent), sorted by that pair; a later entry of the same
                   pair and harness replaces the earlier, as the command's table does; per harness:
                     no entry           "-" Yellow
                     resolution Err     "error" Red
                     resolution Ok      model.effective in its layer's style; then, when effort.effective is Some,
                                        "·" Yellow and the effort in its layer's style; then "  [stale]" or
                                        "  [missing]" Yellow when on_disk is Stale or Missing (drift.md)
                   no agents -> no rows
unmatched          agent of each agent_overrides entry whose matches_installed is false
on_disk            drift.md, Copy state in `winter agents`; reads, writes nothing
```

### `winter agents` over `agent_cells`

```text
# commands/agents.rs; its stdout and stderr stay byte for byte what they are
node      matrix::build, then on_disk := agent_cells::on_disk(cx.files, &matrix); --json takes each entry's
          "on_disk" from it
text      tables(&matrix, &on_disk) rendered as today: the "Code defaults", "Global overrides", "Effective matrix",
          and "Legend" blocks; the first two drop Row.middle, so they keep their four columns tier | claude | codex |
          opencode; "(no installed agents)" when effective is empty; each Segment wrapped in the ANSI code
          of its style when stdout is a terminal: Dim 2, Cyan 36, White 37, Green 32, Yellow 33, Red 31
unmatched report_unmatched(&matrix, ..) of agent_models/matrix.rs, unchanged
```

### Load

```text
# reference: AM/screen.py:174-180,185-186,247-267; product:dashboard-agent-inspection,
# product:dashboard-deliberate-actions (a load writes nothing), engineering:dashboard-session-tracing
starts      AgentView::open; the agent_matrix.refresh action; on_tick when session.init.finished() != seen_runs
            (init-run.md, After a run), which first sets seen_runs to it. Each start is
            work.start(id, WorkKind::Matrix, roots::LOAD_AGENT_MATRIX, task): Work opens the root and hands the task
            ports whose tracer is the root's (runtime.md, Work); a newer start supersedes an older one
task(ports, diagnostics), on the worker's thread:
              ports.cancelled() -> return at once (runtime.md, Work)
              matrix := agent_models::matrix::build(ports.files, ports.start, diagnostics)
                Err(e) -> Outcome::Matrix(Err(e))
              on_disk := agent_cells::on_disk(ports.files, &matrix)
              Outcome::Matrix(Ok(agent_cells::tables(&matrix, &on_disk)))
            matrix::build loads the configuration and its local overlay afresh; on_disk reads each copy afresh;
            nothing of an earlier load is cached. WorkerPorts carry no WriteFiles: a load cannot write. Its WARNING
            records go to `diagnostics`, which runtime.md replays at step 8, as `winter agents` writes them to stderr
on_done Ok  error := None; tables := the new Tables; then After a load (Focus and keys)
on_done Err error := the ConfigError's text; tables, focus, rows, and offsets stay as they were;
            capture(session, Failure { location: "AgentMatrixScreen.open", repository: None,
            cause: Cause::Config(e), title: "config error" }) (error-history.md, Capture)
dropped Err a load that accepts drops, superseded or its view popped (runtime.md, The session, step 6a):
            Outcome::dropped records the same Failure (error-history.md, record: kept, no notice, the fingerprint
            stamped), as the reference's cancelled worker still records it (TUI screens/plugin_action_mixin.py:53-74,
            96-97); a dropped Ok leaves nothing
            # the workspace screen below is untouched: its state, its poll, and its generations are its own
```

### Drawing

```text
# reference: AM/screen.py:54-111,159-172,269-354; AM/matrix_table.py:9-58
rows, top to bottom
  header          session.title, as every screen draws it
  body            every line left between the header and the legend; scrolled vertically by `top`:
    error lines   only while error is Some: safe(message) split at line feeds, each line on a row of its own, the
                  first after "config error:" Red and one space
    "Code defaults"         bold
    table CodeDefaults      columns tier | "" | claude | codex | opencode
    "Global overrides"      bold
    table GlobalOverrides   columns tier | "" | claude | codex | opencode
    "Effective matrix"      bold
    table Effective         columns agent | extension | claude | codex | opencode
    unmatched line          only when Tables.unmatched is non-empty: Yellow,
                            "Overrides matching no installed agent: " + safe(names joined by ", ")
  legend          one line: LEGEND
  footer          runtime.md, Key dispatch, footer: own_footer is [("q", "Back")]; r Refresh and i ws init follow
  notifications   runtime.md, Notices

tables          before the first successful load each table is drawn with no header and no rows
                a table: one header row of its column labels, then its rows; its height is 1 + its rows, at most
                the body's height; its rows from scroll[t] fill what is left of that height
                column widths 25, 21, 48, 48, 48, each with one column of padding on either side
                every cell's text passes through safe; a cell wider than its width, in terminal columns, keeps the
                longest prefix of width - 1 columns, then "…", the kept segments keeping their styles
                CellStyle -> ratatui Style: Dim Modifier::DIM; White Color::Gray, as the command's ANSI 37; Cyan,
                Green, Yellow, Red the Color of that name; the cursor row of the focused table is drawn reversed
                a table wider than the frame is clipped at the right; offset[t] columns are scrolled off its left;
                no scrollbar is drawn
```

### Focus and keys

The keys `on_key` takes; `takes(key)` answers true for exactly these, in the present focus and state. A key reaches
`on_key` only as `Fed::Key`, after the dispatch has fed it (runtime.md, The session, step 6g); a key the view does not
take falls to its native, if any. None is remappable (`product:dashboard-keyboard-control`). Let `t` be the focused
table, `len` its row count, `v` its drawn row lines, and `H` the body's height.

```text
# reference: AM/matrix_table.py:17-58; AM/screen.py:136-138,274-290; Textual widgets/_data_table.py:273-285,
# 2704-2834, containers.py:48-59, screen.py:270-274
any focus
  q                   Transition::Pop; a load in flight is dropped by accepts; a reconciliation run goes on
  Tab                 focus the next of Body, CodeDefaults, GlobalOverrides, Effective, wrapping to Body; a table
                      keeps its row; an empty table is focused like any other
  BackTab             the same, backwards

Focus::Table(t)
  j, Down             rows[t] < len - 1 -> rows[t] + 1; else the next table in TableId order with at least one row
                      gets focus and row 0; none -> nothing moves
  k, Up               rows[t] > 0 -> rows[t] - 1; else the previous table in TableId order with at least one row gets
                      focus and its last row; none -> nothing moves
                      # an empty focused table moves as from row 0
  PageDown            rows[t] := min(rows[t] + v, len - 1), 0 when empty; within t
  PageUp              rows[t] := max(rows[t] - v, 0), 0 when empty; within t
  Ctrl+Home, Ctrl+End rows[t] := 0, or len - 1 (0 when empty)
  h, Left             only while t is wider than the frame: offset[t] -= 1, not below 0
  l, Right            only while t is wider than the frame: offset[t] += 1, not past its width - the frame's width
  Home, End           offset[t] := 0, or its width - the frame's width (0 when it fits)
  Ctrl+PageUp/Down    only while t is wider than the frame: offset[t] -= or += the frame's width, within the same
                      bounds
  Enter               taken; does nothing
  a cursor move scrolls t's rows, scroll[t], by the least amount that shows rows[t]

Focus::Body, only while the body's content is taller than H: Up, Down 1 line; PageUp, PageDown H lines;
  Home, End to the first or last line; `top` stays within the content. h, j, k, l, Left, Right, Enter, and the
  Ctrl keys are not taken

focus moving to a table, by Tab, BackTab, j, k, or a load, scrolls `top` by the least amount that shows the table,
  its first line when it is taller than H

After a load (on_done Ok)
  every scroll[t] and offset[t] := 0, and every rows[t] := 0 but the focused table's
  Focus::Body               the first table in TableId order with at least one row gets focus and row 0;
                            CodeDefaults always has four
  Focus::Table(t)           rows[t] := min(old rows[t], len - 1), 0 when empty; t keeps focus
  # a refresh, the post-run reload, and every other load treat focus the same way
```

### Actions

```text
agent_matrix.refresh   default key r: start a load (Load)
agent_matrix.ws_init   default key i: init-run.md, Starting a run
```

### The dashboard topic

```text
# crates/core/topics/dashboard.md, the agent view's section; reached from the topic workspace-screen.md gives
states  M opens the agent view: the three tables, the legend, and the unmatched-override line `winter agents` shows,
        with each copy's [stale] or [missing]; each open and r re-read the configuration and the copies; a load error
        is shown on the view and kept in the failure history; q and the movement keys of Focus and keys are fixed.
        i runs the bare `ws init` against the configuration on disk, one run at a time for the session; its output is
        not shown; every child gets empty stdin and GIT_TERMINAL_PROMPT=0, and a program that opens the terminal
        itself, such as ssh, is not covered (init-run.md); after 60 s a warning says it is still running; its outcome
        is reported once, a failure is kept in the history, and the view reloads; quitting waits for a run
```
