---
name: shared-look
external: github:c5xlabs/sites#2
code:
  - sites/sites/studio/src/pages/index.astro
  - sites/sites/winter/src/pages/index.astro
---

# Put the look both sites share in one package

Repository: `c5xlabs/sites`. `packages/look/` holds only fonts and marks. Add the styles and components that both
approved designs have in common, so each page is built from them. Delivers `product:shared-look` and the shared half of
`product:link-previews`, under `decision:c5xlabs/site-designs`. It is the first ticket the fleet lands in this
repository for `product:sites-workspace-setup`.

## Change

- `packages/look/` gains the parts that `design/studio/index.html` and `design/winter/index.html` both have: the Sora
  typeface, the colour names and their values, the page margin, heading and link styles, the gold link, and the focus
  outline. There is one set of colours, the dark one: neither site has a light version.
- It gains a page shell with the title, description, canonical address, icons, link-preview tags, and the `release` tag
  of the [spec](../../../spec.md#interfaces), and a header that takes a mark and a list of links.
- Both stand-in pages use the shell and the header. They stay stand-ins, and stay marked `noindex`.
- The documentation pages keep their look.

## Acceptance

- Both sites build, and neither page's folder defines a colour, a font, or a header of its own (`sites:links`, and
  review of the change).
- Each built stand-in has its own title and description, a canonical address on its own domain, and a picture address
  that resolves to a file of its own site (`sites:links`, extended to read those tags).
- With no commit given, the `release` tag says `development`; with one given, it says that commit (`sites:links`).
- In `tool:dev-server`, the header, type, and focus outline match the approved designs at 390 and 1440 pixels
  (`sites:manual`).

## Out of scope

- The studio design has no footer. Winter's comes with its front page, in `epic:docs-home`.
