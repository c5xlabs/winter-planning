---
name: sentinel-commands
depends-on:
  - seat-states
  - sentinel-reports
  - sentinel-notes
  - record-turns
code:
  - blizzard/projects/hub-cli/src/main.rs::dispatch
  - blizzard/projects/hub-cli/commands.json
  - blizzard/tests/fleet-cli/inventory.py
---

# Manage sentinels from the CLI

Adds `sentinel` to `winter hub`, with all an operator can do to one. Delivers the CLI bullets of
`product:manage-sentinels`, `product:definition-file`, and `product:operator-reports`. Spec
[surfaces.md](../spec/surfaces.md#cli). Behind the flag: with it off each command exits 1 saying so.

## Change

- Adds `list`, `show`, `apply`, `get`, `pause`, `resume`, `delete`, `wake`, `notes`, `conversation`, and `reports` to
  `winter hub sentinel`, and lists them among the commands only the native client has.
- `apply` sends the text of the instructions file in place of its path, and refuses a path outside the definition's
  folder.
- `conversation show --follow` prints turns as they arrive.

## Acceptance

- Every route an operator has is reached by a command (`fleet-cli:slice`).
- `get --yaml` given to `apply -` answers `unchanged` (`blizzard:component-test-scoped`).
- A faulty file exits non-zero and prints each fault with its path (`blizzard:component-test-scoped`).
- `../secret.md` as the instructions is refused and never read (`fleet-cli:slice`).
- A sentinel is defined, woken, paused, and removed through the built client against a real hub (`fleet-cli:full`).
- The Python client's contract is unchanged (`blizzard:cli-contract`).
