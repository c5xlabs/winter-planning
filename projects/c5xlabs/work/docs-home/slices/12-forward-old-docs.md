---
name: forward-old-docs
external: github:c5xlabs/sites#22
depends-on:
  - quick-start
  - moving-diagram
  - last-merge
---

# Open Winter's site and forward the old documentation to it

Repositories: `paul-gross/winter-docs`, and the settings of `c5xlabs/sites`. On the day the owner chooses, publish the
new site, turn every old page into one that forwards, and make the old repository read-only. Delivers
`product:one-docs-address` and `product:old-docs-links`, under `decision:c5xlabs/documentation-switch`. The owner does
this, or approves each step.

## Change

1. The repository variable `WINTER_SITE` is set to `open` in `c5xlabs/sites`, and the publish workflow is run by hand.
   `https://winter.c5xlabs.com/docs/` then answers.
2. Right after, one commit replaces everything `winter-docs` publishes with the folder that the forwarding script of
   `c5xlabs/sites` writes. Its GitHub Pages workflow publishes those files as they are, without a site build. Its README
   says where the documentation is now.
3. Every old address is tried.
4. `winter-docs` is archived on GitHub, which keeps its pages up, and a sample of old addresses is tried again.

If the first step fails, nothing else is done and the old documentation stays. If the forwarding is wrong, its one
commit is reverted before the repository is archived.

## Acceptance

- `https://winter.c5xlabs.com/` carries the `release` tag of the published commit, and `/docs/` answers
  (`sites:manual`).
- Each path in `old-addresses.txt`, opened at the old address in a real browser, ends at its page on
  `winter.c5xlabs.com` (`sites:manual`, with a script over the whole list and its output kept in the issue).
- Ten addresses with a section end at that section, and the sample passes again once the repository is archived
  (`sites:manual`).
