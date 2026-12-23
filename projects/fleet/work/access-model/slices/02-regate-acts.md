---
name: regate-acts
external: github:c5xlabs/winter-fleet#2987
depends-on:
  - verb-vocabulary
code:
  - blizzard/src/winter_fleet/hub/api/queue.py::group_chunks
  - blizzard/src/winter_fleet/hub/api/queue.py::get_backlog
  - blizzard/src/winter_fleet/hub/api/work_sources.py::create_work_item
  - blizzard/src/winter_fleet/hub/api/cadences.py::edit_cadence
  - blizzard/src/winter_fleet/hub/api/hosts.py::add_host
  - blizzard/src/winter_fleet/hub/api/projects.py::link_repository
  - blizzard/web/projects/hub/src/app/core/auth/session.domain.ts::hasPermission
---

# Each act under its own verb

Moves the routes of [reach.md](../spec/reach.md) §Verbs on today's routes onto the verb that names their act, and the
board's controls with them. It delivers the split acts of `product:verbs` and the backlog a guest gains under
`product:carry-over`. Areas come with the one gate; here every verb is still held tenant-wide.

## Change

- Every route in that table asks for its new verb, still through today's `require`, and so does the deprecated route
  each one replaces. Adding a host asks for `runner:add`.
- Reading the backlog takes `fleet:view`, so a guest sees it in its order.
- The board shows the backlog, garden, routine, cadence, project, link, and host controls by the same verbs.
- `admin` and `contributor` can do exactly what they could. Applying a configuration file keeps `config:edit`.
- The operator docs' table of roles and permissions follows. A change note tells operators that guests now see the
  backlog.

## Acceptance

- The route classification names each changed verb, and no other route's. Verify with `blizzard:unit-test-scoped`.
- A guest reads the backlog and is refused its reorder; a contributor and an admin get the same answer as before on
  every human route. Verify with `blizzard:component-test-scoped`.
- Each board control shows and hides by its new verb. Verify with `web:unit-test-scoped`.
- The change note passes and the docs' references resolve. Verify with `blizzard:change-notes` and
  `blizzard:docs-references`.

## Out of scope

- The area in a gate, and the area named in a refusal, are `one-gate`'s.
- The verbs a configuration file needs are `config-apply-verbs`'.
