---
name: retire-keys-flag
depends-on:
  - turn-on-keys
---

# Retire the flag

Removes the `access-keys` flag and its off path (`decision:access-keys/flag`). It waits until `blizzard:flag-lifecycle`
lists the flag as due, after a stable release later than the one that turned it on.

## Change

- Every read of the flag, its guards, the board's markers, and the off-path tests go, leaving the on side as it was
  released.
- The name moves to `[retired]` with its scope.

## Acceptance

- No code names the flag, and the registry holds its tombstone (`blizzard:unit-test-scoped`, `blizzard:flag-lifecycle`).
- No released surface changes (`blizzard:compat`, `blizzard:openapi-drift`, `blizzard:contract-drift`).
