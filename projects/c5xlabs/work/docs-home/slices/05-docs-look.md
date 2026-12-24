---
name: docs-look
external: github:c5xlabs/sites#15
depends-on:
  - epic:studio-page
code:
  - sites/sites/winter/astro.config.mjs
---

# Give the documentation the site's look

Repository: `c5xlabs/sites`. The documentation still has Starlight's own look, in a light and a dark version. Give it
the shared one, dark only. Delivers `product:docs-in-the-look`, and the documentation's part of `product:link-previews`,
under `decision:c5xlabs/dark-only`.

## Change

- Every page under `/docs/` uses the colours, typeface, code typeface, mark, gold link, and focus outline of
  `packages/look/`, through Starlight's own styles and component overrides. The values are not copied into the site.
- The documentation is dark for every visitor. There is no theme switch, and a choice stored by the old site has no
  effect.
- The header's mark and the word "Winter" lead to the front page at `/`. Search, the sidebar, and the version beside
  each product stay.
- Each page carries the `release` tag of the [spec](../../../spec.md#interfaces) and a preview picture from the site.
- A page without a description of its own gets one made from its first paragraph when the site is built. The page files
  are not edited: `winter-docs` is still where their words change.

## Acceptance

- With the device set to light and to dark, and with `starlight-theme` stored as `light`, the documentation's home, a
  hand-written page, a command page, and a page with a wide table are dark and use the shared look, at 390 and 1440
  pixels (`sites:manual`).
- Every page under `/docs/` that is not a forwarding page has its own title, a description, the `release` tag, and a
  preview picture that resolves to a file of the site (`sites:links`, which reads those tags).
- No page file under `sites/winter/src/content/` changes (`sites:imported-pages`, and review of the change).

## Out of scope

- The front page and the not-found page, in `front-page`.
- The accessibility check of every documentation page, in `docs-checks`.
