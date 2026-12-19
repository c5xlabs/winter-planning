---
name: version-ports
external: github:c5xlabs/winter#85
depends-on:
  - epic:component-install
---

# Define the version ports and release ordering

Add the [Domain](../spec.md#domain) contracts for `engineering:catalog-completeness`, `engineering:checked-handoff` and
`engineering:default-publication`. The split in [Ownership](../spec.md#ownership) lets `product:component-inventory` and
`product:component-update` share ordering without giving a reader permission to install or edit.

## Change

- In `versions.rs` define `Wanted`, `Published`, `ReleaseCatalog`, `Access` and discovery failures alongside the
  installer's exact types. Implement version comparison and stable maximum selection once.
- Define `CacheView`, `HeldEntry`, `Retirement`, `Removal`, `UserDefaults` and `LockedDefaults` with their entry,
  publication, cleanup and failure results. Keep OS handles behind guards.
- Export the contracts the host and harness consume through `lib.rs`. Record their owners in the architecture guidance.
  Leave host adapters and command registration to their callers.

## Acceptance

- Reordering candidates gives the same descending inventory and stable maximum. Cover `1.9.0` versus `1.10.0`,
  wider-than-64-bit parts, numeric and text suffixes, equal prefixes, ties and stable versus its own RC:
  `winter:unit-test`.
- Flagged prereleases and suffixed versions cannot win latest. No stable candidate differs from failed discovery;
  comparing a default needs neither its catalog row nor that row's flags: `winter:unit-test`.
- Facade doubles can supply just a read view or hold and drop an entry, removal or default guard. A committed warning is
  distinguishable from a rejected write: `winter:component-test`.
- The platform retains explicit exports and the four-package graph: `winter:architecture`, `winter:check`.
