---
name: demo-pictures
external: github:c5xlabs/sites#16
code:
  - sites/sites/winter/scripts/sync.mjs::workspace
---

# Show each demo as a picture that leads to its video

Repository: `c5xlabs/sites`. The seven pages under `/docs/workspace/demos/` load their videos from another host as soon
as they open. Show a still picture that links to the video instead. Delivers `product:no-trackers` and
`product:media-until-assets` for the documentation.

## Change

- `npm run sync` writes a picture in place of the video player. It links to the demo's page in the
  `c5xlabs/winter-workspace` repository, at the pinned release, where GitHub plays the video, and says so beside it.
- The pictures are files of the site, one for each demo, in a web format and 200 KB or less each. Each is a frame of its
  video that shows the subject of the demo, with a text equivalent that says what it shows.
- An import that finds a demo without a picture fails, and names the file to add.
- The demo pages are imported again with this change. Their words stay the same.
- The documentation context says how to add a picture for a new demo.

## Acceptance

- `npm run sync` leaves no change behind (`sites:imported-pages`).
- No page of the built site refers to a picture, video, script, style, or font on another host (`sites:links`, extended
  to fail on one and to name the page).
- Each of the seven pictures shows its demo, and its link opens a page where the video plays (`sites:manual`).

## Out of scope

- Hosting the videos, in `epic:shared-assets`.
