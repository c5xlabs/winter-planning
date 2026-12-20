---
name: turn-on
depends-on:
  - connect-and-work-proof
  - operator-guide
  - agent-guidance
---

# Turn the flag on

Makes `[mcp] enabled` work in the release that carries this change (`decision:mcp-server/rollout-flag`). Every hub keeps
serving no MCP until its operator sets `enabled`.

## Change

- The flag `mcp-server` defaults to on, with a change note that names it and points to the operator's guide.
- The tests of the on path move to the default, and those of the off path stay until the flag retires.

## Acceptance

- The flip and its note agree (`blizzard:flag-lifecycle`, `blizzard:change-notes`).
- A hub with no `[mcp]` table behaves as it did: one listener, `404 mcp-disabled` at `/mcp`
  (`blizzard:component-test-scoped`).
