---
name: board-reach
external: github:c5xlabs/winter-fleet#3121
depends-on:
  - project-reorder
  - narrowed-chunk-views
  - narrowed-stream
code:
  - blizzard/web/projects/hub/src/app/core/auth/session.domain.ts::hasPermission
  - blizzard/web/projects/hub/src/app/core/auth/nav-access.model.ts::navAccess
  - blizzard/web/projects/hub/src/app/board/chunk-dock/chunk-detail.ts::ChunkDetail
---

# The board follows reach per project

Shows each project's work with the controls its viewer's role allows there. It delivers the board half of
`product:project-areas`, `product:area-grants`, and `product:no-project-leaks` with the `can` of
[surfaces.md](../spec/surfaces.md) §Board.

## Change

- `can(verb, projectId?)` over the caller's reach, and over `permissions` for a hub-level one, replaces `hasPermission`
  everywhere, and a chunk, cadence, or project passes its own project. `hasPermission` is deleted.
- A refusal for a missing verb makes the board read the caller's reach again.
- The project picker, the filters, and the navigation show what the caller reaches. Runner pages and the setup pages for
  forges, credentials, and secrets need the tenant-wide view. Projects, work sources, repositories, urgencies, and
  changes show what the caller sees.
- A chunk waiting on a hidden one says it waits on a chunk in another project, with no name or link. A chunk with no
  runner name shows none.
- A dragged card is placed by chunks its viewer may reorder ([visibility.md](../spec/visibility.md) §Reordering within a
  project).
- A link to a hidden chunk shows nothing found.

## Acceptance

- A viewer who is `contributor` in `winter` and `guest` in `blizzard` gets controls on the first's chunks alone, and an
  unscoped control by the tenant-wide verb. Verify with `web:unit-test-scoped`.
- A viewer who may reorder `winter` alone drops a card beside a `blizzard` one and it lands. Verify with
  `web:unit-test-scoped`.
- A viewer granted only `winter` sees no other project in the picker, no runner, forge, credential, or secret page, the
  project's own settings and links, and the waiting line without a name. Verify with `web:unit-test-scoped` and
  `web:story-render`.
- A hub administrator still finds the hub's settings. Verify with `web:unit-test-scoped`.
