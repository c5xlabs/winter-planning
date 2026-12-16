---
name: cache-view
external: github:c5xlabs/winter#88
depends-on:
  - version-ports
---

# Inspect and hold a target cache entry

Implement the read side of [Cache](../spec.md#cache) on `HostVersionCache` for `product:component-inventory` and
`product:component-path`. Under `engineering:checked-handoff` and `engineering:cache-retirement`, holding a path
requires both a validated executable and the identity of the locked directory.

## Change

- Implement `CacheView` enumeration and descriptor-relative inspection. Reuse `entry_dir`, `read_table` and
  `dispatch::validate`; distinguish missing, invalid, incompatible and unreadable entries.
- Implement `HeldEntry` with a bounded shared directory lock, identity recheck, freshly checked manifest bytes and
  absolute executable path. Use the [System](../spec.md#system) limits and close-on-exec descriptors.
- Keep reads free of directory and file creation. Existing CLI callers switch together in `checked-execution`.

## Acceptance

- Empty roots stay absent. Enumeration ignores other targets, invalid version names, locks and staging, surfaces I/O
  errors and uses only the requested role: `winter:component-test`.
- Missing target differs from missing manifest. A malformed identity, unsupported handoff, unsafe relative path, symlink
  at any level, non-regular file or missing execute access cannot yield a usable entry. No binary runs:
  `winter:component-test`.
- Exchanging the directory or changing its manifest between inspection and hold cannot yield the earlier result. A held
  entry exposes only its fresh manifest and native path; dropping it releases the lock: `winter:component-test`.
- Injected limits exercise busy and timeout paths without a 300-second wait. The default wait, poll interval and
  descriptor flags match the system contract: `winter:unit-test`.
