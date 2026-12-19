---
name: default-store
external: github:c5xlabs/winter#91
depends-on:
  - version-ports
---

# Publish one user default atomically

Implement `HostUserDefaults` and `LockedDefaults` from [User defaults](../spec.md#user-defaults) for
`product:component-default` and `engineering:default-publication`. Under
`decision:component-version-management/local-commit`, rename determines whether a failed operation changed the visible
value.

## Change

- Open the private configuration directory and persistent lock relative to the configured root. Bound acquisition by the
  [System](../spec.md#system) limits. Read, validate and retain the current identity and bytes under lock.
- Edit only the requested key with the [Ownership](../spec.md#ownership) `toml_edit` dependency. Update the lockfile and
  notices. Validate the result, sync, recheck the original, rename and sync the parent.
- Clean reserved abandoned temporaries under lock. Distinguish no change, pre-commit failure, commit and durability
  warning. Provide test-only barriers and faults at the publication boundary.

## Acceptance

- Set and clear preserve other roles, unrelated keys and comments outside the key in table, dotted and inline forms. The
  result reparses under the shim grammar: `winter:unit-test`.
- Malformed files, invalid recognised keys, symlinks, multiply linked or non-regular write targets and changed originals
  are refused. Identical sets and absent clears do not publish. New files are private: `winter:component-test`.
- Injected failures through rename leave the original bytes intact. A parent sync failure instead returns the committed
  warning with the new value visible. The next holder removes only abandoned temporary files: `winter:unit-test`.
- A busy lock times out under injected limits and release permits a later writer. The lock persists across publications:
  `winter:component-test`.
- The dependency graph, both configurations and notices pass: `winter:architecture`, `winter:check`.
