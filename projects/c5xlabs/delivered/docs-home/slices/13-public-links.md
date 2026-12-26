---
name: public-links
external: github:c5xlabs/sites#23
depends-on:
  - forward-old-docs
---

# Point Winter's public repositories at its site

Repositories: `c5xlabs/winter`, `c5xlabs/winter-workspace`, `c5xlabs/winter-fleet`, `c5xlabs/winter-fleet-usage`,
`c5xlabs/winter-nvim`, `paul-gross/winter-workflow`, and the `winter-dev` workspace. Lead their links straight to the
new site. Delivers the rest of `product:links-to-winter-site` and of `product:docs-changes-carried-over`.

## Change

- A search of the owner's public repositories for `paul-gross.github.io/winter-docs` finds each link, and each becomes
  its page under `https://winter.c5xlabs.com/docs/`. Each repository gets a pull request of its own.
- Text that ships inside a released program changes in the next release, not in an old one.
- The website address GitHub shows beside `winter`, `winter-workspace`, and `winter-fleet` is
  `https://winter.c5xlabs.com/`.
- `winter-docs` comes out of the `winter-dev` workspace.

## Acceptance

- The same search finds the old address only in archived repositories, release histories, and records of the move
  (`sites:manual`).
- Each changed link opens its page (`sites:manual`).
