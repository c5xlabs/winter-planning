---
name: own-commands
external: github:c5xlabs/winter-fleet#3201
depends-on:
  - sentinel-commands
---

# The sentinel's own commands

Lets a sentinel save its notes, send a report, and find an earlier conversation from inside its session. Delivers the
agent's side of `product:notes-between-wakes` and `product:operator-reports`. Spec
[surfaces.md](../spec/surfaces.md#cli) and [runner.md](../spec/runner.md#held-to-two-tools). Behind the flag.

## Change

- Inside a sentinel `notes` and `conversation` default to its own seat, and `report` sends standard input. Outside one
  `report` is refused.
- The tool's description says how to read what woke it, save notes, report, and look up a conversation.
- Each of these commands' help says the same for an agent that asks for it.

## Acceptance

- Through the tool server, `notes set` then `notes get` answers the pending notes, and a report reaches the feed
  (`blizzard:component-test-scoped`).
- `report` outside a sentinel exits non-zero and sends nothing (`fleet-cli:slice`).
- `conversation list --search` finds an earlier conversation of the same seat (`blizzard:component-test-scoped`).
