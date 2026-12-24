---
name: studio-link
external: github:c5xlabs/sites#20
depends-on:
  - epic:studio-page
code:
  - sites/sites/studio/src/pages/index.astro
---

# Lead from the studio page into Winter's site

Repository: `c5xlabs/sites`. The studio page's Winter link goes to a GitHub repository. Lead it to
`https://winter.c5xlabs.com/`, where the approved front page already answers. Delivers the studio page's part of
`product:links-to-winter-site`, and lets a visitor make the walk of `product:studio-to-winter`.

## Change

- The link at the end of the studio page's walk opens `https://winter.c5xlabs.com/`, in the same tab. Its words stay.
- The other links stay, the one to C5X Labs on GitHub included.

## Acceptance

- At 390 by 844 and 1440 by 900 pixels, following the link from the end of the walk shows the same picture and heading
  in the same place, on the live address (`sites:manual`, with both screenshots in the pull request).
- With reduced motion and without scripts, the link is there and works (`sites:manual`).
- The studio page still passes `sites:links`, `sites:pages`, and `sites:speed`.
