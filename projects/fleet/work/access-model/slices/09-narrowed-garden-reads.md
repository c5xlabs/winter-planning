---
name: narrowed-garden-reads
external: github:c5xlabs/winter-fleet#3066
depends-on:
  - narrowed-reads
code:
  - blizzard/src/winter_fleet/hub/api/cadences.py::list_cadences
---

# The garden keeps to the caller's projects

Moves the garden, routine, scope, cadence, and run routes onto `NarrowedReads`. It delivers `product:project-areas` for
them ([visibility.md](../spec/visibility.md) §Surfaces).

## Change

- Findings, proposals, routines, scopes, cadences, their errands, and runs show rows of visible projects, the read
  services behind them included.
- The census no longer lists these routes as owed.

## Acceptance

- For a member granted only `winter`, the whole answer of each of these routes holds no id, slug, or name of
  `blizzard`'s, counts included. Verify with `blizzard:component-test-scoped`.
- A tenant-wide member's answers are the same as before. Verify with `blizzard:component-test-scoped`.
