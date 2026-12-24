---
name: last-merge
external: github:c5xlabs/sites#21
depends-on:
  - demo-pictures
  - old-addresses
  - publish-winter
code:
  - sites/sites/winter/sources.json
  - sites/context/documentation.md
---

# Bring the last documentation changes over, at the current releases

Repository: `c5xlabs/sites`. Merge `paul-gross/winter-docs` a last time, move each product to its current release, and
make this repository the place where documentation is edited. Delivers `product:docs-changes-carried-over`, under
`decision:c5xlabs/documentation-switch`. It starts when the owner has closed `winter-docs` to changes.

## Change

- `winter-docs` is merged as `context/documentation.md` describes, with its commits and authors kept. The pull request
  lands as a merge commit, never rebased.
- `sources.json` pins the latest stable release of Winter Workspace and Winter Fleet, or the latest release candidate of
  a product that has no stable release. The pages are imported again.
- Hand-written pages that name an older version, or say that a product has no stable release, say what is true of the
  pinned one.
- `old-addresses.txt` is written again from a build of the last `winter-docs` commit.
- `AGENTS.md`, `CONTRIBUTING.md`, and `context/documentation.md` say that documentation is edited here, and lose the
  steps for merging from `winter-docs`.

## Acceptance

- The last commit of `winter-docs` is an ancestor of the branch, by `git merge-base --is-ancestor` (`sites:manual`, with
  the output in the pull request).
- The pages match an import at the pins, and each pin is the latest release on the day (`sites:imported-pages`, and
  `sites:manual`).
- Every old address has its page (`sites:links`), and every page passes `sites:pages`.
- The Workspace quick start's commands run as written with the pinned release (`sites:manual`).
