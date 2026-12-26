---
name: narrowed-refusals
external: github:c5xlabs/winter-fleet#3067
depends-on:
  - narrowed-reads
code:
  - blizzard/src/winter_fleet/hub/domain/projects/model.py::sole_project
  - blizzard/src/winter_fleet/hub/api/problems.py
---

# Refusals name only what the caller sees

Keeps a refusal from telling of a hidden project. It delivers `product:no-project-leaks` for refusals
([visibility.md](../spec/visibility.md) §The narrowed store) and the call that names no project
([reach.md](../spec/reach.md) §The check).

## Change

- A domain refusal carries the ids it names as fields, and one the caller cannot see is written "a chunk in another
  project". A list of projects or work sources holds the visible ones.
- A call that names no project means the only one its caller can see, as the one gate landed it; every refusal this
  slice narrows keeps that rule.

## Acceptance

- For a member granted only `winter`, the refusal of an ingest, a routine run, a proposal, a dependency cycle, and a
  deletion that a `blizzard` chunk blocks holds no id, slug, or name of `blizzard`'s. Verify with
  `blizzard:component-test-scoped`.
- That member's released client ingests without naming a project, as in a tenant that has one. Verify with
  `blizzard:component-test-scoped`.
- A tenant-wide member's refusals say what they said, and keep their released fields. Verify with
  `blizzard:component-test-scoped` and `blizzard:compat`.
