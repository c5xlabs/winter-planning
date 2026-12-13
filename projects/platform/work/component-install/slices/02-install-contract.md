---
name: install-contract
code:
  - winter/crates/platform/src/dispatch.rs::prepare
external: github:c5xlabs/winter#65
---

# Add the install contract and the selection walk

Add the types, ports, and `run_install` of [Domain](../spec.md#domain) and the `run_install` flows of
[Flows](../spec.md#flows), delivering `engineering:shared-selection` and the selection behaviour of
`product:install-selected-versions` behind the `VersionCache` and `ReleaseSource` ports of
`decision:component-install/cache-write-boundary`. No route calls it and neither port has a host adapter yet.

## Change

- Add `crates/platform/src/install.rs` with `Release`, `InstallRequest`, `InstallScope`, `InstallOutcome`, `Limits` and
  `Limits::DEFAULT`, `Bound`, `SourceError`, `InstallError`, `RoleResult`, `InstallFailure`, `InstallReport`, and the
  `ReleaseSource` and `VersionCache` ports, re-exported explicitly from `lib.rs`.
- Carry an optional parent sync error on `InstallOutcome::Fetched` through `RoleResult` as a success.
- `run_install` installs the one release of `InstallScope::Release` without reading any selection file. For
  `InstallScope::Selected` it resolves workspace, hub, and runner in that order through `dispatch::resolve`, records an
  `InvalidConfig` as that role's failure with no version, continues past every failure, and, when nothing was selected
  and nothing failed, returns each searched file once in first-seen order.
- In `dispatch.rs`, `prepare` builds its directory through a new `pub(crate) entry_dir`; dispatch behaviour is
  unchanged.
- Add `ReleaseFork` and `InvalidReleaseRepo` in `install.rs` and export them. For an explicit version derive
  `WINTER_<ROLE>_RELEASE_REPO` from `Role::name()` and bind the normalized repository to that role under
  [Component rehearsal](../spec.md#component-rehearsal) and `engineering:workspace-rehearsal`. Use owned repository
  names in `SourceError` so a failed lookup can name the fork. `ReleaseSource::download` returns the requested archive
  URL for checksum diagnostics.
- Add `install.rs` to the module list of `context/architecture/structure.md` and its test subjects to
  `context/standards/testing.md`.
- The change lands with `Change-Note: none`: nothing a person runs changes.

## Acceptance

- Over an in-memory `ConfigFiles` and port doubles, the selected form installs each role's version under pin,
  `.winterrc`, and user-default precedence, in role order: `winter:component-test`.
- An unreadable or invalid selection file yields that role's failure without a version, and the other roles still
  install; a failed install does not stop the roles after it: `winter:component-test`.
- With no selection anywhere, nothing is installed and `unselected` lists the searched files once each, in first-seen
  order: `winter:component-test`.
- With one role selected and the others not, only that role has a result and `unselected` is `None`:
  `winter:component-test`.
- The named form reads no selection file: `winter:component-test`.
- A cache double returning `Fetched` with a sync warning preserves it in both install forms. The selection walk
  continues and reports later failures separately: `winter:component-test`.
- For each registered role, an exact candidate uses only its own variable. The parser normalizes case, separates
  repository homes, and rejects empty, non-UTF-8, oversized and malformed names, traversal, URLs and credentials.
  Missing keys and installation from selections yield no override. Malformed values for other roles and unknown keys are
  ignored: `winter:unit-test`.
- The existing dispatch unit and component cases pass unchanged: `winter:unit-test`, `winter:component-test`.
- `Limits::DEFAULT` holds the bounds of `engineering:archive-confinement` and `engineering:download-bounds`, and the
  facade's export listing names every new public item: `winter:unit-test`.

## Out of scope

- The cache adapter belongs to `version-cache-adapter`, the network adapter to `github-release-source`, and rendering to
  `install-command`.
