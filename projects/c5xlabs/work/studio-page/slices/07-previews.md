---
name: previews
external: github:c5xlabs/sites#7
depends-on:
  - publish
---

# Show each pull request at an address of its own

Repository: `c5xlabs/sites`. Add the preview workflow, `preview.yml`, of the [spec](../../../spec.md#flows), so the
owner can open a proposed change on their own phone. Delivers `product:change-preview`.

## Change

- A pull request from a branch of this repository builds both sites and uploads them as the preview role, from the
  `preview` environment, to `pr-N-studio/` and `pr-N-winter/`, then invalidates those two folders.
- One comment on the pull request gives both addresses and the commit they show. A later push updates that comment.
- A pull request from a fork gets the checks and no preview: the job does not start, and never sees a secret.
- A newer push to the same pull request replaces a preview that is still being uploaded.
- Without the `HOSTING` variable it ends with a notice and changes nothing.
- It uses the upload script of `publish`, with every file uploaded as revalidated on each visit.

## Acceptance

- Against the stand-in for the `aws` program, each site goes only to its own folder, files the build no longer has are
  deleted there, and nothing outside the two folders is touched (`sites:publish-test`).
- The workflow runs on `pull_request`, never on `pull_request_target`, and only the job that writes the comment may
  write to the pull request (review of the change).
- On the slice's own pull request, once the hosting is applied, both addresses open and the documentation is under
  `/docs/` of the second (`sites:manual`, by the owner).

## Out of scope

- Deleting a preview when its pull request closes. The bucket deletes it after 30 days.
