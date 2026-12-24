---
name: old-addresses
external: github:c5xlabs/sites#18
---

# Prove every old documentation address has a new page, and make the pages that forward

Repository: `c5xlabs/sites`. The old documentation's addresses must keep working after the move. Record them, check that
each has its page here, and add the script that makes the forwarding pages. Builds the
[old documentation addresses](../../../spec.md#old-documentation-addresses) of the spec, for `product:old-docs-links`.

## Change

- `sites/winter/old-addresses.txt` lists every page of a build of `https://github.com/paul-gross/winter-docs`, one path
  a line, sorted, its own forwarding pages included. A script writes the list from a folder that holds such a build.
- `sites:links` fails when a listed path has no page under `/docs/` in the built site, and names it.
- A second script writes the forwarding pages into a folder it is given: one HTML file for each listed path. It leads
  from `https://paul-gross.github.io/winter-docs/PATH/` to `https://winter.c5xlabs.com/docs/PATH/`. Where the page here
  only forwards, the old address leads straight to the last page.
- Each forwarding page has a script that replaces the address and keeps the query and the section, a refresh after 0
  seconds for a visitor without scripts, a canonical link, and a visible link.
- The folder also gets a not-found page that links to `https://winter.c5xlabs.com/docs/`, and `llms.txt`,
  `llms-small.txt`, and `llms-full.txt`, each one line that gives the file's new address.
- Nothing in `paul-gross/winter-docs` changes, and nothing is published.

## Acceptance

- The list equals the pages of a build of `winter-docs` at its current default branch (`sites:manual`, with the commit
  in the pull request).
- Tests in a real browser serve the folder under `/winter-docs/` and open a plain page, a page with a section and a
  query, a path that already forwarded, and an unknown path, with scripts on and off. Each ends at the right address; a
  section and query need scripts (`sites:forwarding-test`, which this slice adds to CI and the matrix).
- Removing a listed page from a built site fails `sites:links`, which names it (`sites:forwarding-test`).

## Out of scope

- Putting the pages in `winter-docs`, in `forward-old-docs`.
