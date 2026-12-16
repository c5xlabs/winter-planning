---
name: version-cache-adapter
depends-on:
  - install-contract
  - release-fixtures
code:
  - winter/crates/platform/src/dispatch.rs::validate
external: github:c5xlabs/winter#66
---

# Build the version cache adapter

Build `HostVersionCache` in `crates/platform/src/install/cache.rs` by the `HostVersionCache::install` and
`sweep_if_free` flows of [Flows](../spec.md#flows) and the cache layout of [Data](../spec.md#data), under
`decision:component-install/cache-write-boundary` and `decision:component-install/component-manifest`. It delivers
`engineering:verified-install`, `engineering:installed-manifest`, `engineering:archive-confinement`,
`engineering:no-quarantine`, `engineering:no-component-run`, `engineering:cached-fetch-offline` for the cache, the lock
wait of `engineering:download-bounds`, and `product:verified-install`, against any `ReleaseSource`.

## Change

- In `dispatch.rs`, `validate` and `Fault` become `pub(crate)` for the cache's checks, with no behaviour change.
- Add `HostVersionCache`, re-exported from `lib.rs`, whose facade doc names it among the platform's effects.
- Judge an existing entry as `dispatch::prepare` would: through the given `ConfigFiles`, `selection::read_table`, and
  `dispatch::validate`, following a symbolic link. A valid entry is present; any other existing entry fails as
  `InvalidEntry`, or `NeedsNewerWinter` naming it, and is never rewritten or removed.
- Fetch the checksum before any write, then take `<target>.lock` with `flock`, polled every `Limits.lock_poll` up to
  `Limits.lock_wait`, judge again under the lock, and sweep dead `.staging-<target>-*` directories.
- On a checksum mismatch, use the URL returned by `ReleaseSource::download` as [Flows](../spec.md#flows) specifies. The
  cache adapter neither chooses a repository nor reconstructs the download URL.
- Download into staging while hashing, map an oversized archive to `Unusable`, stream the xz through `lzma-rust2`'s
  `XzReader` under `Limits.decoder_memory` into `tar`, counting against `Limits.extracted`, and extract only regular
  files and directories under the one top-level directory, with modes masked to `0o755` and no owners, times, or
  extended attributes applied.
- Validate the full manifest with `dispatch::validate`. After replacing the declaration, use `lstat` to require a
  regular file with owner execute permission at the returned path. Never add a missing execute bit.
- Sync the staged tree and publish by one rename. On failure through that rename, remove staging and publish nothing.
  After it succeeds, carry a failed parent sync as a warning on `Fetched`, then attempt staging cleanup and unlock.
  Allow unit tests to inject sync and rename errors at these steps inside the adapter.
- On a present entry, sweep dead staging only when the lock file exists and is free at once.
- `crates/platform/Cargo.toml` gains `sha2`, `tar` without default features, and `lzma-rust2` with only `std` and `xz`;
  `about.toml`'s `accepted` gains whichever of `Apache-2.0`, `ISC`, and `BSD-3-Clause` it does not yet hold and the new
  graph needs, and the third-party notices are regenerated (`tool:notices`).
- In `context/architecture/structure.md`, update the platform's package responsibility, add the Version cache seam and
  its host adapter, the install owner beside `prepare`, and an Install write boundary, and narrow "no route writes a
  cached release" to dispatch. In `context/architecture/changes.md`, record the install adapter's cache write as decided
  under `decision:component-install/cache-write-boundary`. Add the test subjects to `context/standards/testing.md`.
- The change lands with `Change-Note: none`: nothing a person runs changes.

## Acceptance

- A fixture release installs as an entry whose manifest `dispatch::prepare` accepts, whose executable is a regular file
  of mode `0755` or narrower with owner execute set, and none of whose files carries an attribute the archive's PAX
  records named; the archived executable never ran: `winter:component-test`.
- A present release, including one reached through a symbolic link, is `AlreadyPresent` with no source call; entries of
  other roles, versions, and targets are untouched by any install: `winter:component-test`.
- An existing entry with no manifest, an invalid manifest, a non-directory, or a newer handoff fails naming the entry
  and is left byte-identical: `winter:component-test`.
- A checksum mismatch, a truncated archive, each refused entry kind, each size and memory bound under small `Limits`, a
  missing, malformed, or unsupported declaration, handoff `0`, and an executable outside the entry or absent each fail
  with the error the flow names, leave no entry and no staging, and change nothing else in the fixture tree except the
  release's version directory and its persistent `<target>.lock`: `winter:component-test`.
- An unknown version creates no directory in the cache: `winter:component-test`.
- Declared files of mode `0644` or `0655` fail as `Unusable` with no entry or staging left. A `0700` executable retains
  its mode and installs: `winter:component-test`.
- Inject a staging sync failure and a publishing rename failure separately: both return `Cache` and leave no entry or
  staging. Fail only the parent sync: `Fetched` carries the error, the complete entry passes dispatch validation, and a
  retry returns `AlreadyPresent` without a source call: `winter:unit-test`.
- A corrupt download from a non-default repository reports the exact archive URL supplied by the source:
  `winter:component-test`.
- With a launched stand-in holding the lock, a fetch fails as `LockTimeout` naming the lock after a small
  `Limits.lock_wait`; a dead fetch's staging is removed by the next fetch, and by an install of the present release when
  the lock is free: `winter:component-test`.
- The mode masking and path confinement helpers, over `tar` headers built in the test, reject what the flow rejects:
  `winter:unit-test`.
- The notices accept exactly the new graph: `winter:check`.

## Out of scope

- Contention between installs, a waiter taking over from a failed holder, signals, and the built executable belong to
  `prove-install-boundaries`, whose separate processes hold no lock a test fork could copy
  (`context/standards/testing.md`).
