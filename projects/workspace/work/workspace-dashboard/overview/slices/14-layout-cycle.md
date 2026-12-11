---
name: layout-cycle
external: github:paul-gross/winter#770
depends-on:
  - workspace-screen
---

# Cycling the overview's layout

Adds `workspace.cycle_layout`: [workspace-screen.md](../spec/workspace-screen.md), Layout cycle. Delivers the cycling
and configured-default bullets of `product:dashboard-layout-navigation`. Keeping the selected environment and repository
is a registered deviation under `decision:workspace-dashboard/overview/reference-corrections`.

## Change

- The workspace screen handles `workspace.cycle_layout`, so the footer reads r, L, t, q; its `on_action` moves `chosen`
  to the next of Auto, ReposAsColumns, ReposAsRows, and List, in memory only, and puts the grid cursor on the selected
  environment and project in the new layout.
- While the screen is Loading, `chosen` still moves and the selection step is skipped.

## Acceptance

`workspace:unit-test`: unit tests through `Screen` over `TestBackend`:

- Four cycles from Auto go to repos-as-columns, repos-as-rows, list, and Auto again, each label as the configuration
  spells it.
- With the cursor on environment `beta`, project `web`, each cycle leaves the cursor on `beta`/`web`: a grid cell, or
  the list row of that pair on its `Git status` column.
- With the cursor on a label cell, the cursor lands on the first environment or project for the missing side.
- A cycle while Loading makes the first Shown draw the cycled layout.
- With `DefaultKeys`, the workspace screen's footer is r Refresh, L Log, t Cycle layout, q Quit.
- No cycle writes a file: the `SessionFiles` of the fixture are unchanged, so `ws status --json`'s `configured_layout`
  and the next launch read the configured layout.
- `workspace:slice-gate` passes.
