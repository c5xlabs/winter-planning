---
name: sentinel-commands
depends-on:
  - seat-states
  - sentinel-reports
  - sentinel-notes
  - record-turns
code:
  - blizzard/projects/hub-cli/src/main.rs::dispatch
---

# Manage sentinels from the CLI

Adds `sentinel` to both hub CLIs, with all an operator can do to one. Delivers the CLI bullets of
`product:manage-sentinels`, `product:definition-file`, and `product:operator-reports`. Spec
[surfaces.md](../spec/surfaces.md#cli). Behind the flag: with it off each command exits 1 saying so.

## Change

- Adds `list`, `show`, `apply`, `get`, `pause`, `resume`, `delete`, `wake`, `notes`, `conversation`, and `reports` to
  `blizzard hub sentinel` and `winter hub sentinel`.
- `apply` sends the text of the instructions file in place of its path, and refuses a path outside the definition's
  folder.
- `conversation show --follow` prints turns as they arrive.

## Acceptance

- Every route an operator has is reached by a command in both CLIs (`blizzard:unit-test-scoped`, `fleet-cli:slice`).
- `get --yaml` given to `apply -` answers `unchanged` (`blizzard:component-test-scoped`).
- A faulty file exits non-zero and prints each fault with its path (`blizzard:component-test-scoped`).
- `../secret.md` as the instructions is refused and never read, in both CLIs (`blizzard:unit-test-scoped`,
  `fleet-cli:slice`).
- The commands are additions to the CLI contract (`blizzard:cli-contract`, `blizzard:compat`).
