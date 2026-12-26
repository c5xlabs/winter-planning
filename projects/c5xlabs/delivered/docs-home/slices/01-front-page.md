---
name: front-page
external: github:c5xlabs/sites#11
depends-on:
  - epic:studio-page
code:
  - sites/sites/winter/src/pages/index.astro
---

# Build Winter's front page without its movement

Repository: `c5xlabs/sites`. Build the front page of `winter.c5xlabs.com` from `design/winter/`, whole and in the still
form that design shows without WebGL, plus the site's not-found page. Delivers `product:winter-front-page` except its
movement, and Winter's side of `product:studio-to-winter`, under `decision:c5xlabs/site-designs`.

## Change

- The stand-in becomes the approved page: header, opening, "Agents stop colliding", "Work moves on its own", "You decide
  where to step in", the features section, the quick start, "Why Winter?", and the footer, with the design's words.
- It is built from `packages/look/`: its page shell, header, colours, type, and focus outline. A part that only this
  page uses stays in `sites/winter/`.
- A link to `https://paul-gross.github.io/winter-docs/PATH` becomes `/docs/PATH`, on this site. The other links stay.
- The opening follows [where the two front pages meet](../../../spec.md#where-the-two-front-pages-meet).
- Pictures come from the site, in the sizes and formats the design uses. The link preview shows the still picture of the
  opening, as in the design.
- `/404.html` says the address does not exist, in the same look, and leads to the front page and to `/docs/`. It takes
  the place of the not-found page that Starlight makes.
- The page has no script, so its "Copy" buttons wait for `quick-start`. It is no longer marked `noindex`.
- `sites:pages` and `sites:speed` run in CI for Winter's front page and not-found page. The documentation is not checked
  yet.

## Acceptance

- At 390 and 1440 pixels wide, with the device set to light and to dark, the page matches `design/winter/` opened with
  reduced motion, from top to bottom (`sites:manual`).
- The opening has its heading, its picture, and its gold link in the same place as `design/winter/index.html` at 390 by
  844 and 1440 by 900 pixels (`sites:manual`, with the screenshots in the pull request).
- Every link of the design is present, none leads to the old documentation, and each one inside the site resolves, its
  anchor included (`sites:links`).
- Both pages pass the page checks, and the front page the speed check (`sites:pages`, `sites:speed`).

## Out of scope

- The live scene, in `front-page-scene`, and the moving diagram, in `moving-diagram`.
- Trying the quick start's commands, in `quick-start`.
- Publishing: nothing of Winter's site is published by this change.
