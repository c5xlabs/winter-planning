---
name: consistency-axis
external: github:paul-gross/blizzard#2925
depends-on:
  - design-guidance
---

# Design-consistency gardening axis

Declares the `design-consistency` axis of `engineering:consistency-axis` in `blizzard-context`'s garden registry;
follows `decision:ui-design-language/consistency-axis`.

## Change

- `garden/index.md` gains the `design-consistency` row, and the axis gains its own entry: the `hub`, `runner`, and `kit`
  scopes; criteria drawn from the design-language document and the kit parts; a run that judges each screen in the
  feature env's running app (seeded with mock data, as `web:manual-board` and `web:manual-panel` stand it up) or the
  workshop for `kit`, and in source; and a measurement of findings opened and screens judged per scope.
- A scripted walk at fixed widths is not part of a run.

## Acceptance

- The entry and row pass `blizzard-context:markdown-lint`, `blizzard-context:markdown-format`, and
  `blizzard-context:reference-lint`, and the row's trigger is precise (`blizzard-context:manual-reference-check`).
- A cold agent cued to run the axis over the `hub` scope reaches its entry, judges screens in a running feature env and
  in source, and records a measurement (`blizzard-context:manual-cold-eval`).
