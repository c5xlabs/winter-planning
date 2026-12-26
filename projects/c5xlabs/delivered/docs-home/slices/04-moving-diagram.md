---
name: moving-diagram
external: github:c5xlabs/sites#14
depends-on:
  - front-page-scene
code:
  - sites/design/winter/page.js
---

# Move the work through the front page's diagram

Repository: `c5xlabs/sites`. Add the movement of the design's "Work moves on its own" diagram, from
`design/winter/page.js`, and one button that pauses everything on the page that moves by itself. Completes
`product:winter-front-page`, within `product:accessible-pages`.

## Change

- One piece of work travels the diagram as in the design: from the queue, back once from review, and on to landed, with
  the line of text under the diagram following it. Phones get the tall diagram.
- It moves only while the diagram is on screen, and not at all for a visitor who asks for reduced motion.
- A button beside the diagram, in the style of the design's "Copy" button, says "Pause movement" and then "Resume
  movement". It stops and resumes both the diagram and the live scene. The approved design has no such button;
  `product:accessible-pages` requires one, because WCAG 2.2 asks for a way to pause movement that lasts more than five
  seconds.
- The button is absent when nothing moves.

## Acceptance

- The diagram's path, steps, and words match `design/winter/` at 390 and 1440 pixels (`sites:manual`).
- The button works with a keyboard and a screen reader, and after "Pause movement" two screenshots taken two seconds
  apart, with the pointer still, are the same (`sites:manual`).
- With reduced motion or without scripts, the still diagram and the text below it say everything the movement does
  (`sites:manual`).
- The page still passes `sites:pages` and `sites:speed`.
