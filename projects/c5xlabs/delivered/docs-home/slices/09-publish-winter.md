---
name: publish-winter
external: github:c5xlabs/sites#19
depends-on:
  - epic:studio-page
  - docs-checks
---

# Publish Winter's site the way the studio site is published

Repository: `c5xlabs/sites`. The publish workflow, `publish.yml`, publishes the studio site only. Make it able to
publish and put back Winter's site too, and keep that off until the owner opens it. Delivers the publishing part of
`product:one-docs-address`, under `decision:docs-home/opening`.

**Changed since.** Putting back an earlier release was removed for both sites by github:c5xlabs/sites#47
(`decision:c5xlabs/undo-by-revert`).

## Change

- The workflow and its script take the site as a parameter. For Winter they use the `WINTER_BUCKET` and
  `WINTER_DISTRIBUTION_ID` secrets, which exist already, and otherwise the same steps, order, headers, records, cleanup,
  and final check as for the studio site. There is no second copy of the publishing steps.
- Winter's site is published only when the repository variable `WINTER_SITE` is `open`. While it is missing, the run
  builds and checks the site, says in its summary that it was not published, and succeeds.
- A run started by hand can put back an earlier release of either site, and says which.
- One site's failure does not stop or change the other.
- The search index's own file types are uploaded as `application/octet-stream`.
- The first publish replaces the pages copied into Winter's `live/` by hand, and needs no release record of them.
- `AGENTS.md`, `CONTRIBUTING.md`, the README, and the matrix say what a merge publishes, and what the variable does.

## Acceptance

- Against the stand-in for the `aws` program, without the variable no path of the Winter site is uploaded or deleted;
  with it, each site goes only to its own bucket, in the stated order, with the stated headers and content types
  (`sites:publish-test`).
- A rollback of one site leaves the other alone, and an unknown commit changes nothing (`sites:publish-test`).
- A failed Winter upload deletes nothing, and the studio site's result does not change (`sites:publish-test`).
- No step prints a secret's value, and no file names an account id, a bucket, or a distribution (review of the change).

## Out of scope

- Setting the variable. The owner does it, in `forward-old-docs`.
