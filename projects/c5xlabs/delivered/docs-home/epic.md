---
epic: docs-home
refinement: outline
status: delivered
external: github:c5xlabs/sites#10
---

# Winter's site and its documentation

A standalone epic; its requirements are inline below.

## The problem

Winter's documentation sits at a personal GitHub address that does not say whose it is. `winter.c5xlabs.com` shows the
approved front page, placed there by hand, but its links lead away to that old address, and a correction to it needs
another copy by hand. Addresses people have already saved must survive the move.

## The outcome

`winter.c5xlabs.com` opens with the whole front page of the approved Headlight design, its features section included,
which says what Winter is and does and leads to installing it. The documentation for all of Winter is beneath it at
`/docs/`, with the same look as the studio page, and dark only like it (`decision:c5xlabs/dark-only`). It opens at the
current release of each product. Every old address leads to the same page in its new place, and the READMEs and the
studio page link to the new one.

## Left for later

- A page that goes deeper than the front page's features section belongs to `epic:winter-features`. The front page needs
  nothing from it.
- Updating the documentation after each release is part of making the release (`decision:c5xlabs/docs-with-releases`).
  This epic opens the site at the releases current that day.
- Shared images and videos belong to `epic:shared-assets`. Until then this site follows `product:media-until-assets`.

## What this epic is not

It does not write or correct what the pages say about a product, beyond the version numbers that follow a release. That
is planned in the product's own project, such as `epic:fleet/documentation` for Winter Fleet, and published here.

## Depends on

- `epic:studio-page`, for the repository, the shared look, the page checks, the hosting, and the way a change is
  published and previewed.
- The design the owner approved for Winter's front page, under `decision:c5xlabs/site-designs`.

## Requirements

### The whole front page (product:winter-front-page)

A visitor to `winter.c5xlabs.com` reads the approved page from its opening to its footer and can go on from every part
of it.

Acceptance:

- The page has every section of the Headlight design, its features section included, with the design's words.
- Each link to the documentation opens the matching page of the same site.
- An address that does not exist shows a not-found page, in the same look, with a way to the front page and to the
  documentation.
- A visitor can pause movement that starts by itself and goes on for more than five seconds.

### A quick start that works (product:front-page-quick-start)

A visitor who follows the front page's quick start gets the result it promises, with the releases that are current that
day.

Acceptance:

- Every command works as written with the latest release of each product.
- The page names no version, so a release does not make it wrong. Its link to a Workspace release leads to the latest
  stable one, or to the list of releases while there is no stable one.
- One press copies a block of commands.

### Documentation that belongs to the site (product:docs-in-the-look)

A reader who goes from the front page to the documentation can tell that it is the same site, and can go back.

Acceptance:

- The documentation uses the shared colours, type, and mark, and is dark on every device.
- Its header leads to the front page.
- Each product's section says which release it describes.

### One place to read, all the way through (product:one-docs-address)

A reader finds the documentation at one address at any time: the old one until the new site is ready, and the new one
from then on, under `decision:c5xlabs/documentation-switch`.

Acceptance:

- The old site stays up and current while the new one is built, and the new one can be seen only in previews.
- Publishing `winter.c5xlabs.com/docs/` and replacing the old pages with forwarding ones happen together, one right
  after the other, on the day the owner chooses.
- From that day a merged change to Winter's site is live within ten minutes, and a bad one is undone by reverting it, as
  on the studio site.

### Every old link still works (product:old-docs-links)

A person who saved a link to any page of the old documentation lands on the matching page of the new one.

Acceptance:

- `winter-docs` holds only forwarding pages, one for each page the old site had, including the old paths that already
  forwarded. Each leads to its matching page and keeps the section the link named.
- Every old address is tried before `winter-docs` is made read-only and a sample is tried again afterwards.

### Nothing lost in the move (product:docs-changes-carried-over)

A correction made to the old documentation while the new site is being built is in the new site when it opens.

Acceptance:

- Until the switch, documentation is changed only in `winter-docs`, and the copy takes only changes to its structure and
  look.
- Those changes are merged from `winter-docs` into `c5xlabs/sites` regularly, and a last time just before the switch,
  with `winter-docs` closed to changes from that merge on. The merge keeps their commits and authors.
- At the switch, every `winter-docs` commit up to the forwarding pages is in `c5xlabs/sites`.
- From the switch on, documentation changes go only to `c5xlabs/sites`, and `winter-docs` comes out of the `winter-dev`
  workspace once it is read-only.

### Every link leads here (product:links-to-winter-site)

A person who meets Winter on the studio page or on GitHub is sent to its site, not to an address that forwards.

Acceptance:

- The studio page's Winter link opens `winter.c5xlabs.com`.
- The READMEs of Winter's public repositories, and the address GitHub shows beside each, lead to the new site.
