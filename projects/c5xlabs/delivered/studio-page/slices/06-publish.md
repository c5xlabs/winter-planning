---
name: publish
external: github:c5xlabs/sites#6
depends-on:
  - studio-page
---

# Publish the studio site when a change is merged

Repository: `c5xlabs/sites`. Nothing publishes from this repository. Add the publish workflow, `publish.yml`, of the
[spec](../../../spec.md#flows), for the studio site only. Delivers the rest of `product:studio-publishing` and puts
`product:studio-address` in front of visitors, under `decision:c5xlabs/hosting`.

## Change

- A push to the default branch, or a run started by hand on it, builds the merged commit, runs the checks, and publishes
  the studio site as the publish role, from the `production` environment.
- Publishing follows the spec's [data layout](../../../spec.md#data): the release copy and its record first, then
  `live/` in the stated order with the stated headers, then an invalidation of every path, then the cleanup.
- It then fetches the front page until its `release` tag names the new commit, and fails after five minutes.
- A first version may already be in `live/`, copied there by hand before this workflow existed. The first publish
  replaces it whole, and needs no release record of it.
- Two publishes never overlap, and a running one is never cancelled.
- Without the `HOSTING` variable it ends with a notice and changes nothing, so this can land before the owner has
  applied the hosting. The owner's first publish is then a run started by hand.
- Winter's site is built and checked, and not published: `decision:c5xlabs/documentation-switch`.
- `AGENTS.md`, `CONTRIBUTING.md`, and the README say what landing on `master` now does.

## Acceptance

- The publishing steps are a script that a test runs against a stand-in for the `aws` program. The test asserts the
  order, headers, and content types of every upload, that the release's record comes after its copy, that the cleanup
  keeps 20 releases and the live one, and that a failed upload stops before anything is deleted (`sites:publish-test`,
  which this slice adds to CI).
- No path of the Winter site is ever uploaded (`sites:publish-test`).
- No step prints a secret's value, and no file names an account id, a bucket, or a distribution (review of the change).
- After the first publish, `https://c5xlabs.com` serves the page, within ten minutes of the merge or the manual run
  (`sites-infra:manual`, by the owner).

## Out of scope

- Publishing Winter's site, in `epic:docs-home`.
- Putting back an earlier release, in `rollback`.
