---
name: design-guidance
external: github:paul-gross/blizzard#2924
depends-on:
  - kit-selection
  - ref-and-link
  - panel-inset
  - layout-primitives
  - record-head
  - measure-tokens
---

# Design-language guidance in blizzard-context

Writes the document of `engineering:design-guidance` in `blizzard-context`, following
`decision:ui-design-language/guidance-scope`.

## Change

- `blizzard-context` gains the design-language document where `engineering:design-guidance` places it: the colour roles
  and what earns gold, when a section becomes its own panel, and status as text in dense rows.
- Each repeated shape is named by its kit part, never restated as spacing or colour.

## Acceptance

- The document and its routing row pass `blizzard-context:markdown-lint`, `blizzard-context:markdown-format`,
  `blizzard-context:markdown-prose-lint`, and `blizzard-context:reference-lint`, and the row's trigger is precise
  (`blizzard-context:manual-reference-check`).
- A cold agent cued to build a new record detail pane, starting at blizzard-context's hub, reaches the document, reaches
  for the record header, panel stack, and ref, and picks colours by role (`blizzard-context:manual-cold-eval`).
