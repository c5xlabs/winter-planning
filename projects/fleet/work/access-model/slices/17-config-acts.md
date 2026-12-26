---
name: config-acts
external: github:c5xlabs/winter-fleet#3071
depends-on:
  - chunk-acts
code:
  - blizzard/src/winter_fleet/hub/domain/config/authoring.py::ConfigAuthoring
  - blizzard/src/winter_fleet/hub/domain/graph/lifecycle.py::GraphLifecycleService
---

# Who changed the configuration

Records who changed a configured record, by a route or from a file. It delivers `product:acts-by-person` for
configuration ([work.md](../spec/work.md) §Acts).

## Change

- The services behind projects and their landing order, links, checks, forges, credentials, secrets, work sources,
  repositories, urgencies and their order, and graphs take the `Principal` and record their act. The settings are
  `tenant-acts`'s, except in a file.
- A configuration file records one act for each record it changes.

## Acceptance

- Each kind of record writes its act with its name as it was then, and none holds a secret's value. Verify with
  `blizzard:component-test-scoped`.
- An applied file writes one act per changed record and none for the rest, and a file that fails writes none. Verify
  with `blizzard:component-test-scoped`.
