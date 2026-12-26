---
name: narrowed-export
external: github:c5xlabs/winter-fleet#3069
depends-on:
  - narrowed-reads
code:
  - blizzard/src/winter_fleet/hub/api/config.py::export_config
  - blizzard/src/winter_fleet/hub/api/config.py::export_config_full
  - blizzard/src/winter_fleet/hub/api/config.py::list_changes
  - blizzard/src/winter_fleet/hub/api/events.py::list_events
  - blizzard/src/winter_fleet/hub/api/events.py::list_activity
---

# Exports and history of one's own projects

Keeps what is read in bulk to what its reader can see: the configuration export, the record of changes, events,
activity, analytics, spend, and transcripts. It delivers `product:no-project-leaks` for them
([visibility.md](../spec/visibility.md) §Surfaces).

## Change

- Every configuration export, whichever route serves it, holds the visible projects and what they link, each routine's
  graph by name, and urgencies. For a caller without the tenant-wide view, and nobody else, `omitted` names the sections
  left empty. Applying refuses a document that carries it.
- Configuration changes, events, activity, analytics, spend, and transcripts show rows of visible projects. A row with
  no project or chunk, and a filter by runner, need the tenant-wide view.
- The exports and the record of changes ask for `fleet:view` at the tenant today. They ask for it in any area, so a
  member of some projects reads them.
- An answer that streams keeps its narrowed scope until its last row is sent.
- The census no longer lists these routes as owed.

## Acceptance

- A member granted only `winter` exports a document that declares `winter`, nowhere mentions `blizzard`, a forge, or a
  credential. Applied back unchanged it is refused, by an admin's hand too. Verify with
  `blizzard:component-test-scoped`.
- That member's events, activity, changes, analytics, spend, and transcripts hold no id, slug, or name of `blizzard`'s
  or of a runner, streamed answers included. Verify with `blizzard:component-test-scoped`.
- A tenant-wide guest's export and lists are the same as before. Verify with `blizzard:component-test-scoped`.
- The schema, the web client, and the change note are current, and the addition is no break. Verify with
  `blizzard:openapi-drift`, `web:client-drift`, `blizzard:compat`, and `blizzard:change-notes`.
