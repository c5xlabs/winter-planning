---
name: retire-entry
external: github:c5xlabs/winter#101
depends-on:
  - cache-view
---

# Detach and reclaim a single cache directory

Extend `HostVersionCache` with `Retirement` and `Removal` under [Cache](../spec.md#cache) for
`product:remove-component-version` and `engineering:cache-retirement`.
`decision:component-version-management/local-commit` separates the protected rename from potentially slow cleanup.

## Change

- Lock the installer's persistent target file, then the entry exclusively if present. Pin and recheck directory identity
  without requiring a valid manifest. Allow absence without creating an entry.
- Detach by unique sibling rename, sync the parent and return publication status. Finish cleanup relative to opened
  directories under the target lock. Preserve a pending cleanup path on failure.
- Share link-safe recovery with the installer sweep and subsequent removal. Add test-only barriers around detach under
  [Host and fixture bindings](../spec.md#host-and-fixture-bindings). Leave authorization to `uninstall-command`.

## Acceptance

- A shared launch guard, busy target lock or changed directory prevents detach within injected limits. Dropping a
  removal guard without detaching leaves the complete entry: `winter:component-test`.
- Absent, corrupt and valid target directories give the specified outcomes. Siblings, other targets, version root and
  persistent lock survive: `winter:component-test`.
- Linked parents, locks and target are refused. Links inside a detached tree are unlinked, never followed, during both
  cleanup and recovery. Outside decoys survive: `winter:component-test`.
- Failures before rename retain the whole entry. A sync error after rename is a committed warning; failed cleanup leaves
  only hidden data. Either recovery path reclaims it without promotion or reuse: `winter:unit-test`.
