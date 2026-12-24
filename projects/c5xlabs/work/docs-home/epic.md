---
epic: docs-home
refinement: outline
status: planned
---

# Documentation at Winter's address

A standalone epic; its requirements are inline below.

## The problem

Winter's documentation sits at a personal GitHub address that does not say whose it is, and Winter has no site for it to
belong to. Addresses people have already saved must survive the move.

## The outcome

`winter.c5xlabs.com` opens with the whole front page of the approved Headlight design, its features section included,
which says what Winter is and does and leads to installing it. The documentation for all of Winter is beneath it at
`/docs/`, with the same look as the studio page, and dark only like it (`decision:c5xlabs/dark-only`). It opens at the
current release of each product. Every old address leads to the same page in its new place, and the READMEs and the
studio page link to the new one.

## What this epic is not

It does not write or correct what the pages say about a product. That is planned in the product's own project, such as
`epic:fleet/documentation` for Winter Fleet, and published here.

## Depends on

- `epic:studio-page`, for the repository, the shared look, the hosting, and the way a change is published.
- The design the owner approved for Winter's front page, under `decision:c5xlabs/site-designs`.

## Requirements

### One place to read, all the way through (product:one-docs-address)

A reader finds the documentation at one address at any time: the old one until the new site is ready, and the new one
from then on, under `decision:c5xlabs/documentation-switch`.

Acceptance:

- The old site stays up and current while the new one is built, and the new one can be seen only in previews.
- Publishing `winter.c5xlabs.com/docs/` and replacing the old pages with forwarding ones happen together, one right
  after the other.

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
