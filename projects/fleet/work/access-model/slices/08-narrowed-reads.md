---
name: narrowed-reads
depends-on:
  - one-gate
code:
  - blizzard/src/blizzard/hub/api/events.py::list_events
  - blizzard/src/blizzard/hub/api/events.py::list_activity
  - blizzard/src/blizzard/hub/api/urgencies.py::list_urgencies
  - blizzard/src/blizzard/hub/api/projects.py::list_projects
  - blizzard/src/blizzard/hub/api/config.py::list_changes
  - blizzard/src/blizzard/hub/api/work_sources.py::list_work_sources
---

# Reads keep to the caller's projects

Gives every view route read repositories narrowed to where the caller holds the gate's verb. It delivers
`product:project-areas` and `product:tenant-records` on reads ([visibility.md](../spec/visibility.md) §The narrowed
store, [visibility.md](../spec/visibility.md) §Surfaces). Chunk views, the export, and the stream need more than the
predicate and have slices of their own.

## Change

- A route's read repositories, and the views it assembles, are opened on the narrowed scope. Domain services, sweeps,
  and runner routes keep the tenant's and never hand theirs to a view.
- Lists of projects, work, events, activity, configuration changes, urgency counts, analytics, spend, and transcripts
  show the rows [visibility.md](../spec/visibility.md) §Surfaces allows. `?project=` naming a hidden project answers as
  an unknown one.
- Forges, credentials, secret names, hosts, runners, and settings take `fleet:view` at the tenant.
- A refusal that names a record the caller cannot see says "a chunk in another project".

## Acceptance

- A census of the view routes fails one that takes an unnarrowed read repository. Verify with
  `blizzard:unit-test-scoped`.
- For a member granted only `winter` in a store that also holds `blizzard`, every read route's whole answer holds no id,
  slug, or name of `blizzard`'s. Verify with `blizzard:component-test-scoped`.
- That member lists the work sources and repositories `winter` links, every graph, and every urgency, and is refused
  hosts, runners, forges, credentials, and secret names. Verify with `blizzard:component-test-scoped`.
- A tenant-wide guest's answers are as before. Verify with `blizzard:component-test-scoped`.
- The fleet reads stay as fast as they were for a tenant-wide member. Verify with `blizzard:manual-fleet-read-latency`.
