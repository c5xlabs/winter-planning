---
name: release-resolution
external: github:c5xlabs/winter#90
depends-on:
  - version-ports
---

# Resolve requests and acquire one guarded release

Build the shared `Wanted` resolution and `ensure_ready` flows in
[Exact installation and launch](../spec.md#exact-installation-and-launch) for `product:versionless-install`,
`product:one-off-version` and `engineering:release-access`. Under `decision:component-version-management/install-scope`,
only the exact installer can publish a release.

## Change

- Pass exact requests through. Resolve latest once for the requested role and target, distinguishing offline, no stable
  release and a failed traversal. Return the exact identity even when the winner lacks a checksum.
- Give `ensure_ready` only the optional exact source, not a catalog. Inspect first. Acquire only on absence with online
  access, then take a freshly validated entry guard. Carry any committed fetch warning with the result without producing
  an install outcome row.
- Expose these use cases against ports. Leave effective selection, explicit installation reports and CLI wiring to the
  entrypoints.

## Acceptance

- An exact request never enumerates releases. An offline latest request has no catalog; a failed or empty catalog cannot
  reach the installer. A complete catalog resolves just one winner: `winter:component-test`.
- A ready entry only needs a hold, even online. Offline absence returns the exact missing release. Invalid, incompatible
  and unreadable entries call neither source nor installer: `winter:component-test`.
- An online miss installs exactly once and holds the same release afterwards. Lost identity fails with retry guidance; a
  missing checksum, verification failure or failed hold never tries a lower release: `winter:component-test`.
- A parent sync warning survives both a successful and a failed hold. It neither triggers another download nor converts
  a successful acquisition into an error: `winter:component-test`.
