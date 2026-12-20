---
name: retire-flag
depends-on:
  - turn-on
---

# Retire the flag

Removes `agent-access` and every off path, under `bzh:flags-procedure`, and closes `decision:agent-access/one-flag`. It
can be built once the lifecycle check lists the flag as due: a stable release later than the one that turned it on has
shipped.

## Change

- Every read of the flag, its route and field guards, its board checks, and its off-path tests are removed. What they
  guarded stays as released.
- The name moves to `[retired]`, keeping its scope.

## Acceptance

- No code names the flag and the registry holds no unread entry (`blizzard:unit-test-scoped`).
- The lifecycle check no longer lists it as due (`blizzard:flag-lifecycle`).
- No route, field, command, or key changes (`blizzard:compat`).
