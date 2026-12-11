---
name: activity-delivery
external: github:paul-gross/blizzard#2603
depends-on:
  - activity-chunks
  - forge-seed-routes
code:
  - blizzard-mock/src/blizzard_mock/mock_data/domain/hub/bounce_seed.py::compose_bounce
  - blizzard-mock/src/blizzard_mock/mock_data/domain/hub/artifact_seed.py::compose_artifact
---

# Pull requests, landings, and bounces in the activity kind

Builds delivery in the activity kind: Delivery and the bounce envelope in spec [Flows](../spec/fixture-format.md#flows),
the delivering and pull-request checks of [Domain](../spec/fixture-format.md#domain), and the `checks_pending` hold of
[Presence](../spec/fixture-format.md#presence). It delivers the second bullet of `product:one-world` and
`engineering:bulk-apply` for pull requests, artifacts, landings, and bounces. It replaces `activity-chunks`'s `delivery`
sub-module and its interim refusal.

## Change

- Each pull request of a chunk goes to the forge as a `/_seed/batch` `pull` item with its commits, or with one commit
  touching `.blizzard-fixture/<chunk key>` when it declares none. Step 4 compares the pull requests the forge holds
  through the same route with `check`.
- Each open or merged pull request, whatever its chunk's status, gets a `git_commit` artifact whose data is
  `<branch>:<head_sha>`, with `forge` the repository's origin URL and `repo` its `owner/repo`. A merged one also gets
  its `delivery_repo_landed` row and its `merged/<repo>` asset artifact, each naming the merge commit the forge put on
  the base. Every landing is written with no `repository_id`.
- Chunks in `delivering` are written. Each open pull request is held with checks pending, so the land node polls in
  place until its `poll_timeout`.
- Bounces are written with the land node's `bounce-envelope` artifact for their cause, carrying the chunk's pull
  requests, and a `bounce-cap` escalation is accepted after more bounces than the land node's cap.
- Step 3 refuses a delivering chunk without a pull request in each of its repositories, a pull request whose state
  disagrees with the chunk's status and node, and a bounce cause that is not a land-node choice or `poll-timeout`.

## Acceptance

- A delivering chunk across two repositories, one merged and landed and one open with checks pending, reads so on the
  board; each branch is in the origin at its pull request's `head_sha`, and the land node answers `pending` for the open
  one (`blizzard-mock:e2e`, `web:manual-board`).
- A done chunk's merged pull request leaves its commits on the base branch.
- Two conflict bounces and a failed-check bounce read in one chunk's history; a `bounce-cap` escalation after more
  bounces than the cap applies, and one after fewer is refused.
- The applied world passes `blizzard dev check-invariants`.
- A pull request the forge holds, declared in a different state, is reported unreconciled naming `state`, and nothing is
  written for it.
- A second apply creates no second pull request and writes nothing. Writing N pull requests takes one `check` and one
  write request per batch on a first apply, and a rerun only the `check`; their artifacts, landings, and bounces take
  one insert per table per batch, read by the round-trip counter (`blizzard-mock:unit-test-scoped`).
