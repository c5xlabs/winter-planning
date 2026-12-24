---
epic: studio-page
refinement: outline
status: ready
external: github:c5xlabs/sites#1
---

# Studio page

A standalone epic; its requirements are inline below.

## The problem

The C5X Labs profile on GitHub already sends people to `c5xlabs.com`, and nothing answers there. A person who wants to
know who makes Winter meets an error at the first link they try.

## The outcome

`c5xlabs.com` is one page worth stopping at. It shows the C5X Labs mark, says in a sentence or two that this is Paul
Gross's studio and what it makes, and presents Winter as its product. The visitor leaves for Winter, for the owner's
writing, or for GitHub. Publishing it also puts in place what Winter's site will reuse: the one repository for both
sites, their shared look, and the owner's own hosting.

## Left for later

- Winter's own site and the documentation's move belong to `epic:docs-home`. Until then the Winter link goes to its
  GitHub repository and the documentation link to the address in use today. The copied documentation is not published
  from the new repository before that epic's switch.
- Shared images and videos belong to `epic:shared-assets`.

## What this epic is not

It has no blog, news, contact form, mailing list, or page per product.

## Depends on

- The owner applying the hosting, which the first publish needs: `decision:c5xlabs/dns-service` and
  `decision:c5xlabs/hosting`.
- The design the owner approved, under `decision:c5xlabs/site-designs`.

## Requirements

### Ready for the fleet to build (product:sites-workspace-setup)

The owner can hand the sites' tickets to the fleet, because the work has its repositories and a workspace to be done in.

Acceptance:

- `c5xlabs/sites` exists as `decision:c5xlabs/repository-origin` describes, with the documentation, the studio page, and
  Winter's front page each in a part of its own.
- The publishing workflow that came with the copy is removed before it can run, so the documentation still has one
  public address.
- The private hosting repository exists.
- Both repositories are projects in the `winter-dev` workspace and are connected to the fleet's hub, and the fleet has
  built and landed one small ticket in each.
- `winter-docs` stays in the workspace until the documentation has switched.

### One page that says it all (product:studio-introduction)

A visitor reads one page and knows whose studio this is and what it makes.

Acceptance:

- The first screen on a phone shows the C5X Labs name and mark, one sentence on what the studio is, and a way to Winter.
- The page names Paul Gross as the person behind it, using only what the owner's public profiles already say.
- The page matches the design the owner has approved, in light and in dark.

### A way onward (product:studio-links)

A visitor always has a clear next step, and the most prominent one is Winter.

Acceptance:

- Winter appears with a one-line description that matches its README, and says it is made of the `winter` launcher,
  Winter Workspace, and Winter Fleet.
- The page links to `grosscode.net` and to C5X Labs on GitHub.
- A second product could be added beside Winter without redesigning the page.

### Reached at its own address (product:studio-address)

A visitor who types or follows the domain arrives securely, however they write it.

Acceptance:

- `https://c5xlabs.com` serves the page, and `www.c5xlabs.com` and plain `http` lead to it.
- An address that does not exist shows a not-found page with a way back.
- The domain is served from the owner's own infrastructure.

### One look to share (product:shared-look)

A visitor who later goes from the studio page to Winter's site can tell that they belong together.

Acceptance:

- The colours, type, header, and footer of the approved design are shared parts that a second site in the same
  repository can use without copying them.

### Seen before it is live (product:change-preview)

The owner looks at a proposed change on a real address, on their own phone, before approving it.

Acceptance:

- A pull request made by the owner or their agents shows a link to a working copy of the changed site.
- Search engines are told not to list the copy, and it disappears within a month.

### Published by a merge (product:studio-publishing)

The owner approves a change by merging it and does nothing else to publish it.

Acceptance:

- A proposed change is checked for broken links and against the project's accessibility, speed, and preview requirements
  before it can be judged ready.
- A merged change is live within ten minutes.

### Undone quickly (product:quick-rollback)

When a published change turns out to be wrong, the owner puts the earlier version back first and fixes it afterwards.

Acceptance:

- One action restores a chosen earlier version within ten minutes, without a code change.

## Open questions

- **Product owner:** Whether the page stays dark for a visitor whose device asks for a light appearance, as the approved
  design does. The recommendation is yes, because the scene is a night. Until the owner says otherwise it is built as
  approved, and `product:studio-introduction` is checked with the device set to light and to dark.
