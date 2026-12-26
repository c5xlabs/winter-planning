---
name: rollback
external: github:c5xlabs/sites#8
depends-on:
  - publish
---

# Put back an earlier release

**Built, then removed.** The owner decided that a bad change is undone by reverting it
(`decision:c5xlabs/undo-by-revert`), and github:c5xlabs/sites#47 took this out for both sites. The rest of this page is
what was built at first.

Repository: `c5xlabs/sites`. Let the owner restore an earlier release from GitHub, on a phone if need be, without a
build or a code change. Delivered the first form of `product:quick-rollback`.

## Change

- Starting the publish workflow by hand takes an optional commit. With one, it copies that release to `live/` with the
  same order, headers, invalidation, and final check as a publish, and builds nothing.
- A commit whose release has no record, or that is not in the bucket, is refused before anything changes, and the
  message lists the releases that can be put back, newest first.
- A short form of a commit works when only one kept release matches it.
- The cleanup does not run after a rollback, and never deletes the live release.
- The next merge publishes as usual, so a rollback lasts until then. The run's summary says so.
- The contributor context gains the steps for the owner.

## Acceptance

- Against the stand-in for the `aws` program: a kept release is restored whole, with the content types and headers of a
  publish; an unknown, incomplete, or ambiguous commit changes nothing and exits non-zero (`sites:publish-test`).
- The workflow has no build step on this path (review of the change).
- After two publishes, the owner puts the first back and sees it at `https://c5xlabs.com` within ten minutes
  (`sites:manual`, by the owner).
