---
name: docs-checks
external: github:c5xlabs/sites#17
depends-on:
  - front-page
  - docs-look
  - demo-pictures
code:
  - sites/.github/workflows/ci.yml
---

# Check every page of Winter's site

Repository: `c5xlabs/sites`. The page checks run for the studio site and Winter's front page only. Run them for the
documentation too, and fix what they find, so the whole site may be published. Delivers `product:accessible-pages`,
`product:link-previews`, and `product:no-trackers` for the documentation.

## Change

- CI runs `sites:pages` on every page of Winter's built site, at the widths the [spec](../../../spec.md#flows) gives. A
  page that only forwards to another is checked for its link and nothing else.
- Faults are fixed where they come from: the look, a component, the page's rendering, or the import script. A fault that
  only a change of a page's words can fix is corrected in `winter-docs`, so it is listed in the pull request, and the
  check names that page and rule as a known exception.
- The run is split so that the whole of CI takes 10 minutes or less.
- The verification matrix says that the checks cover both sites.

## Acceptance

- `sites:pages` passes on every page of both sites, in CI, and its output gives the number of pages checked, which
  equals the number of pages built.
- A documentation page given a fault in a test is reported by its address and rule (`sites:pages-test`).
- Search finds a page by a word in its text, with the keyboard alone (`sites:manual`).

## Out of scope

- A speed limit for documentation pages. `product:quick-on-a-phone` sets one for front pages.
