---
name: narrowed-export
depends-on:
  - narrowed-reads
code:
  - blizzard/src/blizzard/hub/api/config.py::export_config
  - blizzard/src/blizzard/hub/api/config.py::export_config_full
---

# A configuration export of one's own projects

Keeps a configuration export to what its reader can see, for `product:no-project-leaks`
([visibility.md](../spec/visibility.md) §Surfaces).

## Change

- Both exports hold the visible projects and what they link, graphs' names, and urgencies.
- For a caller without the tenant-wide view, `forges`, `credentials`, `secrets`, and `settings` are absent rather than
  empty.

## Acceptance

- A member granted only `winter` exports a document that validates, declares `winter`, and nowhere mentions `blizzard`
  or a tenant-only section. Verify with `blizzard:component-test-scoped`.
- A tenant-wide guest's export is the same document as before. Verify with `blizzard:component-test-scoped`.
