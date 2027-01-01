---
name: sentinel-commands
external: github:c5xlabs/winter-fleet#3201
depends-on:
  - seat-states
  - sentinel-reports
  - sentinel-notes
code:
  - blizzard/projects/hub-cli/src/main.rs::dispatch
  - blizzard/projects/hub-cli/commands.json
  - blizzard/tests/fleet-cli/inventory.py
---

# The rest of the commands

Completes `winter hub sentinel` with all an operator can do to one. Delivers the rest of the CLI bullets of
`product:manage-sentinels`, `product:definition-file`, and `product:operator-reports`. Spec
[surfaces.md](../spec/surfaces.md#cli). Behind the flag: with it off each command exits 1 saying so.

## Change

- Adds `notes` and `reports` to `winter hub sentinel`, and lists them among the commands only the native client has.
- `show` gives each seat's state and why one waits, and `apply --dry-run` the runners that could serve the definition.

## Acceptance

- Every route an operator has is reached by a command (`fleet-cli:slice`).
- A sentinel's notes are corrected and its reports read through the built client against a real hub (`fleet-cli:full`).
- The Python client's contract is unchanged (`blizzard:cli-contract`).
