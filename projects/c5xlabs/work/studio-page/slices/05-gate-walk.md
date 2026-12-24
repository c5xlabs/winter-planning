---
name: gate-walk
external: github:c5xlabs/sites#5
depends-on:
  - studio-page
code:
  - sites/design/studio/gate.js::run
---

# Add the walk through the mark

Repository: `c5xlabs/sites`. Add the movement of `design/studio/gate.js` to the studio page: the mark stands as a gate,
and scrolling walks the visitor through it to Winter. Completes `product:studio-introduction` and the studio page's side
of `product:studio-to-winter`, within `product:accessible-pages` and `product:quick-on-a-phone`.

## Change

- The scene becomes a module of the studio site, with the camera, light, snow, and pacing of the design.
- It starts only when WebGL 2 is available and the visitor has not asked for reduced motion. Otherwise, or when the
  graphics context is lost, the page is the still one, whole.
- It loads after the page's words and still picture, stops drawing when it is off screen or the tab is hidden, and draws
  fewer pixels when frames come slowly.
- The walk ends on the picture at the size and place that
  [where the two front pages meet](../../../spec.md#where-the-two-front-pages-meet) states.

## Acceptance

- At 390 by 844 and 1440 by 900 pixels, the page at the start, middle, and end of the walk matches
  `design/studio/shots/` (`sites:manual`).
- With the walk at its end, the edges of the word "Winter" are within 1% of the viewport's width of where
  `design/winter/index.html` shows them at the same size (`sites:manual`, with the two screenshots in the pull request).
- With reduced motion, with scripts blocked, and with WebGL off, the page is the still one and nothing moves
  (`sites:manual`).
- Links and Markdown still pass, and so does every page check that exists when this lands (`sites:links`).
