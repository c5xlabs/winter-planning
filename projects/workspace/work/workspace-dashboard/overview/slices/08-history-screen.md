---
name: history-screen
external: github:paul-gross/winter#764
depends-on:
  - session-state
  - default-keys
---

# The failure history screen

Adds the screen that lists the session's failures: [error-history.md](../spec/error-history.md), The history screen and
Keys, with the System row of `dashboard/history.rs` and the `ratatui-widgets` row of [runtime.md](../spec/runtime.md)'s
dependency table, which this first screen names. Delivers the list and clear bullets of
`product:dashboard-error-history` under `decision:workspace-dashboard/overview/error-retention`.

## Change

- `dashboard/history.rs` gains the history screen, `ScreenKind::History`, implementing `Screen`: a copy of the entries
  taken when it is built and on r and c, the table newest first with the cursor on the newest row, the detail of the
  selected row, and the empty text.
- `on_key` takes exactly the keys of Keys, and `takes` answers true for those alone; `own_footer` is q Back, c Clear, r
  Refresh. The screen binds no action, and `handles` answers false for every one.
- Every string of an entry is drawn through `safe`, a message's first line in the table, and the message and stderr
  split at line feeds in the detail.

## Acceptance

`workspace:unit-test`: unit tests drawing the screen into ratatui's `TestBackend`, with a `Session` over a `MemoryHost`:

- Three captured failures show newest first, with Time `HH:MM:SS`, Where, git as the subcommand and args or `—`, Exit or
  `—`, and the message's first line.
- The detail of a `Repo` failure shows the bold message, then `when:` as local ISO 8601 to the second, `where:`,
  `repo:`, `cmd:` as `$ git <subcommand> <args>`, `cwd:`, `exit:`, and `stderr:` with the stderr trimmed, each line feed
  of the message and stderr starting a row; a `Config` failure shows `when:` and `where:` alone.
- With no entry, the table is empty and the detail reads `No errors captured in this session.` dim.
- A failure captured while the screen is open shows only after r; c empties the history and its notification stamps, and
  the screen shows the empty text.
- `on_key`: q answers `Pop`; c and r act; Up, Down, PageUp, PageDown, Ctrl+Home, and Ctrl+End move the cursor and the
  detail follows; Left, Right, Home, and End scroll the table; Tab, BackTab, and Enter change nothing; each answers
  `Some`, and `x` answers `None`; `takes` is true for exactly those keys.
- A message holding ESC is drawn with `^[`.
- `workspace:slice-gate` passes.
