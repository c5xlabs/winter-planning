---
name: retire-flag
depends-on:
  - turn-on
---

# Retire the flag

Removes the flag once a stable release has shipped with it on, which leaves `[mcp] enabled` as the only switch
(`decision:mcp-server/rollout-flag`). It is due when `blizzard:flag-lifecycle` lists the flag.

## Change

- Every guard of `mcp-server` collapses to its on side, the tests of the off path go, and the name moves to the
  registry's retired list.

## Acceptance

- No code names the flag (`blizzard:unit-test-scoped`), and its retirement is recorded (`blizzard:flag-lifecycle`).
- No released surface changes but the flag's own answer (`blizzard:compat`).
