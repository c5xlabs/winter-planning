---
name: default-commit
external: github:c5xlabs/winter#92
depends-on:
  - selection-view
  - release-resolution
---

# Commit a default against the observed selection

Implement the edit side of [Default changes](../spec.md#default-changes) for `product:component-default`,
`product:first-run-install`, `product:component-update` and `engineering:default-publication`. Apply
`decision:component-version-management/competing-defaults` at the locked reread.

## Change

- Accept the caller's original baseline for `First`, `Set`, `Clear` or `Upgrade`. Resolve each candidate once and hold
  its verified entry before locking configuration. Clear needs no entry or release source.
- Hold the candidate across a fresh view seeded from the locked user file. Check its identity, both selection results
  and the expected default before storing. Return the effective override and any publication warning.
- On a lost first run drop both guards, then acquire the winner once. Other conflicts return stale. Retain only the
  launch guard when returning a prepared choice to the caller.

## Acceptance

- Recording doubles observe the [Cache](../spec.md#cache) lock order, no configuration lock during discovery or
  acquisition, and release on every error. Clear performs no cache operation: `winter:component-test`.
- An unreadable locked view, mismatched guard or changed baseline prevents the edit. Different-role changes survive; the
  returned override reflects the fresh selection: `winter:component-test`.
- A competing first selection wins even when the candidates differ. The loser acquires it outside both original guards
  without a second write. A failed save keeps the download and produces no launchable result: `winter:component-test`.
- A post-rename warning still returns the committed choice; a failed acquisition never reaches `store`:
  `winter:component-test`.
- Fetch warnings survive a lost first run, a failed edit and a committed edit with its own warning. Each remains
  associated with the release that produced it: `winter:component-test`.
