---
name: agent-view-focus
external: github:paul-gross/winter#783
depends-on:
  - agent-view-screen
---

# Focus, movement, and scrolling in the agent view

Adds the agent view's focus chain and every key it takes beyond `q`, and the focus a load keeps or sets. Builds
[agent-view.md](../spec/agent-view.md), Focus and keys, whole, with the cursor row, `scroll`, `offset`, and `top` of
Drawing. Delivers the focus-kept and cross-table bullet of `product:dashboard-agent-inspection`, and the agent view's
own keys of `product:dashboard-keyboard-control`: none is remappable, and each reaches `on_key` only as `Fed::Key` after
the dispatch has fed it.

## Change

- `AgentView` gains `focus: Focus`, `rows`, `offset`, `scroll`, and `top`; `Focus` and `TableId` are agent-view.md,
  Domain's. Focus starts on the body.
- `on_key` takes, and `takes` answers true for exactly, the keys of Focus and keys in the present focus and state: `q`,
  Tab, and BackTab in any focus; in a table, j, k, Down, Up, PageDown, PageUp, Ctrl+Home, Ctrl+End, Home, End, Enter,
  and, only while the table is wider than the frame, h, l, Left, Right, Ctrl+PageUp, and Ctrl+PageDown; on the body,
  only while its content is taller than the body, Up, Down, PageUp, PageDown, Home, and End. Every other key answers
  `None`.
- j and k cross to the next or previous table with at least one row, landing on row 0 or the last row; a cursor move
  scrolls the table's rows by the least amount that shows the row; focus moving to a table scrolls `top` by the least
  amount that shows it.
- After a load: every `scroll` and `offset` is 0 and every row 0 but the focused table's; from the body, focus goes to
  the first table with a row, row 0; a focused table keeps focus and its row, clamped, 0 when empty.
- The focused table's cursor row is drawn reversed.

## Acceptance

- `workspace:unit-test`: unit tests of `on_key` and `takes` over an `AgentView` holding fixed `Tables` (four tier rows,
  two global rows, three agent rows) and a fixed frame size: from the last code-default row, j lands on the first global
  row; from the last global row, j lands on the first agent row; from the first agent row, k lands on the last global
  row; at the last agent row j moves nothing; with Global overrides empty, j from the last code-default row lands on the
  first agent row.
- `workspace:unit-test`: Tab from the body goes to each table in turn and back to the body, BackTab the reverse;
  PageDown, PageUp, Ctrl+Home, and Ctrl+End stay within the table, an empty table giving row 0; Enter is taken and
  changes nothing.
- `workspace:unit-test`: in a frame narrower than a table, l and Right scroll it one column up to its width less the
  frame's, End jumps there, Home returns to 0, and Ctrl+PageDown moves a frame's width; in a frame wider than every
  table, `takes` answers false for h, l, Left, Right, Ctrl+PageUp, and Ctrl+PageDown and true for Home and End.
- `workspace:unit-test`: on the body, Up, Down, PageUp, PageDown, Home, and End scroll `top` within the content when it
  is taller than the body, and none is taken when it fits; h, j, k, and Enter are never taken on the body.
- `workspace:unit-test`: unit tests of the session over a ScriptedTerminal, `SessionFiles` of
  `epic:workspace-dashboard/overview`, which the test edits mid-session, a scripted `RunPrograms`, and a `MemoryHost`:
  - with a terminal shorter than the view, from the body, End brings the unmatched-override line on screen;
  - focus on the second global row, then `r`: after the load the cursor is on the same table and row;
  - with a declared tier `zeta` in the local file, which sorts last, focus on the last global row, `zeta` removed from
    the file, then `r`: the cursor is on the new last global row;
  - after a failed first load focus stays on the body, and the next successful load puts the cursor on Code defaults,
    row 0.
- `workspace:unit-test`: a key outside the list, `x` and Esc among them, answers `None` from `on_key` and false from
  `takes` in every focus.
- `workspace:slice-gate` passes.
