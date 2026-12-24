---
name: studio-page
external: github:c5xlabs/sites#3
depends-on:
  - shared-look
code:
  - sites/sites/studio/src/pages/index.astro
---

# Build the studio page without its movement

Repository: `c5xlabs/sites`. Build `c5xlabs.com` from `design/studio/`, in the still form that design shows without
WebGL, plus its not-found page. This is the whole page for a visitor who blocks scripts or asks for reduced motion.
Delivers `product:studio-introduction`, `product:studio-links`, and the not-found page of `product:studio-address`,
under `decision:c5xlabs/site-designs`.

## Change

- The stand-in becomes the approved page: header, opening sentence, Winter section, and the section on who makes it,
  with the design's words unchanged and its links leading where they lead there.
- The still pictures of the design are served from the site in the sizes it uses, and the picture of the Winter section
  follows [where the two front pages meet](../../../spec.md#where-the-two-front-pages-meet).
- `/404.html` says the address does not exist, in the same look, and leads back to the front page.
- The link preview shows `packages/look/marks/social-preview.png`. The page is no longer marked `noindex`.
- The page has no script.
- It is dark on every device, with no light version (`decision:c5xlabs/dark-only`).

## Acceptance

- At 390 and 1440 pixels wide, with the device set to light and to dark, the page matches the still state of
  `design/studio/` opened with reduced motion (`sites:manual`).
- The first screen at 390 by 844 pixels shows the mark, the name, the opening sentence, and the link to Winter
  (`sites:manual`).
- Every link of the design is present and resolves; internal ones are checked by `sites:links`.
- A second product can be added as one more section without changing the Winter section's markup or styles (review of
  the change).

## Out of scope

- The walk through the mark, in `gate-walk`.
