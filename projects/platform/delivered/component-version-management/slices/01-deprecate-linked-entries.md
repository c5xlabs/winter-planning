---
name: deprecate-linked-entries
external: github:c5xlabs/winter#82
depends-on:
  - epic:launcher-shim
---

# Deprecate symlinks below the version cache root

Give users of linked entries a migration path before `engineering:checked-handoff` tightens validation for
`product:first-run-install`. Under `engineering:release-versions` and
[Compatibility and rollout](../spec.md#compatibility-and-rollout), a released capability needs deprecation in an earlier
release.

## Change

- Add a `deprecated` note under `winter/changes/unreleased/` explaining the affected cache paths and how to replace
  links with real directories and regular executables. Keep linked entries working during deprecation.
- Define `winter:manual-cache-upgrade` in the verification matrix and exercises. Use a disposable cache and recorder to
  check linked and regular entries. Include how to verify the note in an earlier stable tag before enforcing refusal,
  and how to check the exact reinstall with a loopback release once the installer is available.

## Acceptance

- The new note validates and the released history remains intact: `winter:notes-check`, `winter:notes-owed`.
- The deprecation phase of `winter:manual-cache-upgrade` runs the same selection through a link and after replacing it
  with regular files. The procedure distinguishes a released deprecation from an unreleased note.
- The exercise and matrix entry resolve: `winter:manual-context-references`.

## Out of scope

`checked-execution` enforces refusal after the deprecation ships. Release timing belongs to the maintainer.
