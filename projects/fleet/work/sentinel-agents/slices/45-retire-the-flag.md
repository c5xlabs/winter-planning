---
name: retire-the-flag
depends-on:
  - turn-sentinels-on
code:
  - blizzard/src/winter_fleet/foundation/flags/registry.toml::retired
---

# Retire the flag

Removes the `sentinels` flag and its off path. Closes `decision:sentinel-agents/behind-a-flag`, following
`bzh:flags-procedure`. It waits for a stable release later than the one that turned the flag on.

## Change

- Every read of the flag, its route and command guards, the board's guard, and the off-path tests go.
- The name moves to the registry's retired list. Every route, key, and command stays as released.

## Acceptance

- No code names the flag, and the registry holds its tombstone (`blizzard:unit-test-scoped`, `blizzard:flag-lifecycle`).
- The surface contracts are unchanged (`blizzard:openapi-drift`, `blizzard:cli-contract`, `blizzard:config-contract`,
  `blizzard:compat`).
