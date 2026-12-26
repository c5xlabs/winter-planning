---
name: front-page-scene
external: github:c5xlabs/sites#13
depends-on:
  - front-page
code:
  - sites/design/winter/scene.js::start
---

# Light the front page's scene

Repository: `c5xlabs/sites`. Add the live scene of `design/winter/scene.js` to Winter's front page: a lamp and falling
snow over the word in the ice, and the inside of the ice behind the rest of the page. Adds the scene to
`product:winter-front-page`, within `product:accessible-pages` and `product:quick-on-a-phone`.

## Change

- The scene becomes a module of the Winter site, with the design's camera, light, snow, and pacing.
- It starts only when WebGL 2 is available and the visitor has not asked for reduced motion. Otherwise, or when starting
  fails or the graphics context is lost, the page is the still one, whole.
- It begins on the same picture as the still page, so nothing jumps when it takes over, and it loads after the page's
  words.
- It stops drawing when the tab is hidden, and draws fewer pixels and less snow when frames come slowly.
- It can be paused and resumed by the page. The button for that is in `moving-diagram`.

## Acceptance

- At 390 by 844 and 1440 by 900 pixels, the page at each section matches the pictures in `design/winter/shots/`
  (`sites:manual`).
- With reduced motion, with scripts blocked, with WebGL off, and after a lost context, the page is the still one and
  nothing moves (`sites:manual`).
- The page still passes `sites:pages`, and `sites:speed` with the scene running.

## Out of scope

- The diagram of work moving through its steps, in `moving-diagram`.
