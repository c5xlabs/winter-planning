---
name: agent-cells
external: github:paul-gross/winter#781
depends-on:
  - epic:agent-ready-operation/harness-projection
code:
  - winter-workspace/crates/core/src/commands/agents.rs::run
  - winter-workspace/crates/core/src/commands/agents.rs::text
---

# One builder of the agent tables for `winter agents` and the dashboard

Moves the rows, cells, legend, and copy states of `winter agents` out of its command file into `agent_cells`, which the
agent view will render too. Builds [agent-view.md](../spec/agent-view.md), System (the `agent_cells.rs` and
`commands/agents.rs` rows and their architecture rows), the `agent_cells` block of Domain, and Interfaces, `agent_cells`
and `winter agents` over `agent_cells`. Serves `engineering:dashboard-observation-consistency` and the agreement bullet
of `product:dashboard-agent-inspection`: the view and the command cannot show one cell differently. Waits on the copy
state `epic:agent-ready-operation/harness-projection` adds to `winter agents`, whose computation this slice moves into
`agent_cells::on_disk`.

## Change

- `crates/core/src/agent_cells.rs` holds `CellStyle`, `Segment`, `Cell`, `Row`, `Tables`, `LEGEND`, `on_disk`, and
  `tables` as agent-view.md, Domain, gives them, with the rules of Interfaces, `agent_cells`, but `Tables.unmatched` and
  its rule, which `agent-view-screen` adds with the drawing that reads it. It writes nothing and names no dashboard or
  ratatui type.
- `commands/agents.rs::run` takes each entry's copy state from `agent_cells::on_disk(cx.files, &matrix)`; `--json` reads
  `on_disk` from it. `text` renders `agent_cells::tables`, dropping `Row.middle` from the first two tables and wrapping
  each segment in its ANSI code when stdout is a terminal, and renders its Legend block from `agent_cells::LEGEND` in
  place of its own inline legend. `report_unmatched` stays on `&Matrix`, unchanged.
- The command's stdout and stderr stay byte for byte what they are, with `--json` and without.
- `context/architecture/structure.md` of `winter-workspace` gains the `agent_cells.rs` row, which may call
  `agent_models` and `harness::copies`, and which names `commands/agents.rs` as a caller: the module table has only a
  `commands/` row, so the edge is stated in the new row.

## Acceptance

- `workspace:component-test`: `crates/core/tests/agents.rs` and harness-projection's copy-state component tests of
  `winter agents` pass unchanged. The unit tests in `commands/agents.rs` that test the moved rules move with them to
  `agent_cells`.
- A unit test of `tables` over a fixture `Matrix`: Code defaults lists the four built-in tiers in `BUILT_IN_TIERS` order
  with Dim segments; a Global overrides cell set by the local file is the effective id in its layer's style, then two
  spaces and `(config.local.toml)` Yellow; an unmapped cell is `-` Yellow; an agent cell is model, `·` and effort, then
  two spaces and `[stale]` Yellow when its copy is stale; an inherited effort adds no `·`; a failed cell is `error` Red;
  a missing harness is `-` Yellow; two entries of one (extension, agent) give one row, the later winning.
- A unit test of `on_disk`: an entry with no `NativeAgent` is `None`; the others answer `OnDisk::status` index for
  index.
- A unit test: `LEGEND` holds the five labels in order with their styles.
- `workspace:slice-gate` passes.

## Out of scope

- The view that draws `Tables`, and `Tables.unmatched`: `agent-view-screen`.
