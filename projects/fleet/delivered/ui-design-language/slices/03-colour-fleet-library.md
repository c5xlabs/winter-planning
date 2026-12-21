---
name: colour-fleet-library
external: github:paul-gross/blizzard#2914
depends-on:
  - role-tokens
  - palette-check
code:
  - blizzard/web/projects/fleet/src/lib/chunk/chunk-detail/chunk-facts.ts::ChunkFacts
  - blizzard/web/projects/fleet/src/lib/transcripts/transcript-viewer.ts::TranscriptViewer
---

# Colour pass over the fleet library

Moves the fleet library's stylesheets outside `core/design/` and `kit/` (chunk, transcripts, host, shell, and `core/`
outside `core/design/`) onto the tokens `role-tokens` added, toward `engineering:colour-roles`; follows
`decision:ui-design-language/colour-by-role` and `decision:ui-design-language/gold-is-emphasis`, and applies the spec's
gold table.

## Change

- Each stylesheet in scope names colour through role, `--viz-*`, surface and edge tokens, and `--black`; a `color-mix()`
  names a role.
- Gold stays only on identifiers, row subjects, and headline numbers: fact-list values take `--c-body`, versions and
  dates `--c-meta`, transcript entry kinds their `--viz-*` tokens, and the awaiting-human marker `--c-warn`.
- Every stylesheet in scope leaves `PALETTE_EXEMPT_FILES`.

## Acceptance

- The gate passes with none of the scope's stylesheets exempt (`web:structural-gate`).
- The chunk tile, chunk detail, chunk page, transcripts, and board header read gold only where the gold table allows, at
  `phone` and `desktop` (`web:manual-board`), and the runner app's chunk page and board the same (`web:manual-panel`).
