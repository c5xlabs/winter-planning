---
name: colour-hub-board
external: github:paul-gross/blizzard#2915
depends-on:
  - role-tokens
  - palette-check
code:
  - blizzard/web/projects/hub/src/app/board/glance/glance-view.ts::GlanceView
  - blizzard/web/projects/hub/src/app/graphs/graph-diagram.ts::GraphDiagram
  - blizzard/web/projects/hub/src/app/graphs/graph-diagram-node-shape.ts::GraphDiagramNodeShape
---

# Colour pass over the hub board

Moves the hub's board, graphs, delivery, events, shell, core, and login stylesheets, and the app's root `styles.css`,
onto the tokens `role-tokens` added, toward `engineering:colour-roles`; follows
`decision:ui-design-language/colour-by-role` and `decision:ui-design-language/gold-is-emphasis`, and applies the spec's
gold table.

## Change

- Each stylesheet in scope names colour through role, `--viz-*`, surface and edge tokens, and `--black`; a `color-mix()`
  names a role.
- Gold stays only on identifiers, row subjects, and headline numbers; versions and dates take `--c-meta`, a graph's
  failure `--c-bad` and its selection `--c-selected`, its node kinds, retry edges, and migration exit their `--viz-*`
  tokens, and the track timeline its `--viz-track-*` tokens.
- The side nav's active items move from gold to `--c-selected` (`decision:ui-design-language/selection-colour`), and
  blocked and waiting states take `--c-warn`.
- Every stylesheet in scope leaves `PALETTE_EXEMPT_FILES`.

## Acceptance

- The gate passes with none of the scope's stylesheets exempt (`web:structural-gate`).
- The board, graphs, delivery, events, and shell read gold only where the gold table allows, a graph's failure in
  `--c-bad` and its selection and the side nav's active item in `--c-selected`, at `phone` and `desktop`
  (`web:manual-board`).
