---
name: narrowed-reads
depends-on:
  - one-gate
code:
  - blizzard/src/winter_fleet/hub/api/urgencies.py::list_urgencies
  - blizzard/src/winter_fleet/hub/api/projects.py::list_projects
  - blizzard/src/winter_fleet/hub/api/work_sources.py::list_work_sources
---

# Reads keep to the caller's projects

Moves the view routes onto `NarrowedReads`, kept to where the caller holds the gate's verb. It delivers
`product:project-areas` and `product:tenant-records` on reads ([visibility.md](../spec/visibility.md) §The narrowed
store, [visibility.md](../spec/visibility.md) §Surfaces). Chunk views, the export and history, and the stream need more
than the predicate and have slices of their own.

## Change

- What a route returns is read, and its views assembled, through `NarrowedReads`, the read services of `hub/domain`
  included. Domain services, sweeps, and runner routes keep the tenant's and never hand theirs to a view.
- Projects, work items, work sources, repositories, the garden, routines, scopes, cadences, runs, and urgency counts
  show the rows [visibility.md](../spec/visibility.md) §Surfaces allows. `?project=` naming a hidden project answers as
  an unknown one.
- Forges, credentials, secret names, hosts, runners, subscriptions, settings, the environment timeline, and a runner's
  next claim take the tenant's gate.
- A domain refusal carries the ids it names as fields, and one the caller cannot see is written "a chunk in another
  project".

## Acceptance

- A census of the view routes fails one that takes the tenant's read ports, and lists by name the routes the chunk,
  export and history, and stream slices still owe. Verify with `blizzard:unit-test-scoped`.
- For a member granted only `winter` in a store that also holds `blizzard`, the whole answer of every read route off
  that list holds no id, slug, or name of `blizzard`'s, and neither does the refusal of an ingest, a routine run, a
  proposal, or a deletion that a `blizzard` chunk blocks. Verify with `blizzard:component-test-scoped`.
- That member lists the work sources and repositories `winter` links, every graph, and every urgency, and is refused
  hosts, runners, forges, credentials, and secret names. A listed source or repository names no forge or credential, and
  no released field became null. Verify with `blizzard:component-test-scoped` and `blizzard:compat`.
- A tenant-wide guest's answers are as before. Verify with `blizzard:component-test-scoped`.
- A tenant-wide member's chunk list, queue, and backlog issue the same number of statements as before, however many
  chunks there are. Verify with `blizzard:component-test-scoped`.
