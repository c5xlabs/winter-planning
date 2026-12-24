---
name: narrowed-reads
external: github:c5xlabs/winter-fleet#3016
depends-on:
  - one-gate
code:
  - blizzard/src/winter_fleet/hub/api/urgencies.py::list_urgencies
  - blizzard/src/winter_fleet/hub/api/projects.py::list_projects
  - blizzard/src/winter_fleet/hub/api/work_sources.py::list_work_sources
---

# Reads keep to the caller's projects

Moves the first view routes onto `NarrowedReads`, kept to where the caller holds the gate's verb, and sets the census
that holds every other one to it. It delivers `product:project-areas` and `product:tenant-records` for projects, their
links, and work ([visibility.md](../spec/visibility.md) §The narrowed store, [visibility.md](../spec/visibility.md)
§Surfaces).

## Change

- `NarrowedReads` holds chunk records and projects today, and opens only over a set of projects. It gains a read type of
  its own for each other read these routes use, and opens over every project for a tenant-wide caller.
- What a route returns is read, and its views assembled, through `NarrowedReads`, the read services of `hub/domain`
  included. Domain services, sweeps, and runner routes keep the tenant's and never hand theirs to a view.
- Projects, work items, work sources, repositories, and urgency counts show the rows
  [visibility.md](../spec/visibility.md) §Surfaces allows. `?project=` naming a hidden project answers as an unknown
  one.
- A work item's author names its runner only to a caller with the tenant-wide view.
- Forges, credentials, secret names, hosts, runners, subscriptions, settings, the environment timeline, and a runner's
  next claim take the tenant's gate.

## Acceptance

- A census of the view routes fails one that takes the tenant's read ports, and lists by name each route a later slice
  still owes. Verify with `blizzard:unit-test-scoped`.
- For a member granted only `winter` in a store that also holds `blizzard`, the whole answer of every read route off
  that list holds no id, slug, or name of `blizzard`'s. Verify with `blizzard:component-test-scoped`.
- That member lists the work sources and repositories `winter` links, every graph, and every urgency, and is refused
  hosts, runners, forges, credentials, and secret names. A listed source or repository names no forge or credential, and
  no released field that is never null became null. Verify with `blizzard:component-test-scoped` and `blizzard:compat`.
- No work item gives that member a runner's id or name. Verify with `blizzard:component-test-scoped`.
- A tenant-wide guest's answers are the same as before. Verify with `blizzard:component-test-scoped`.
- A tenant-wide member's chunk list, queue, and backlog issue the same number of statements as before, however many
  chunks there are. Verify with `blizzard:component-test-scoped`.
