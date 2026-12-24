---
name: connection-commands
depends-on:
  - connection-oversight
code:
  - blizzard/projects/hub-cli/src/main.rs::dispatch
  - blizzard/tests/fleet-cli/inventory.py
---

# Connections from the CLI

Adds `winter hub connection list [--all]` and `winter hub connection end ID` ([Oversight](../spec.md#oversight)), to the
native client alone (`decision:access-model/new-commands`). Serves `product:standing-connection`.

## Change

- `list` shows each connection's app, what it acts as, when it was last used, and whether it has ended; `--all` shows
  the tenant's, with each person. Both commands take `--json`.
- `end` ends one connection by id.
- With the flag off, both commands exit 1 saying so.

## Acceptance

- Output and exit codes are pinned for a person's list, an admin's `--all`, a refusal, and a hub with sign-in off
  (`fleet-cli:slice`).
- Both commands are on the parity suite's list of those only the native client has (`fleet-cli:slice`), and the Python
  client's surface is unchanged (`blizzard:cli-contract`).
