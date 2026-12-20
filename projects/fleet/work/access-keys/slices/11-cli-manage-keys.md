---
name: cli-manage-keys
depends-on:
  - key-routes
code:
  - blizzard/src/blizzard/hub/cli/__init__.py::hub
  - blizzard/projects/hub-cli/src/main.rs::dispatch
---

# Create, list, and revoke keys from the CLI

Adds `hub key create`, `list`, and `revoke` to both CLIs ([CLI](../spec.md#cli)). Delivers the CLI's part of
`product:manage-keys`, `product:key-expiry`, and `product:key-oversight`.

## Change

- The three commands call `key-routes`' API. `--replace` finds the live key of that name; `revoke` takes an id where two
  live keys share a name.
- `create` prints the value once. `list` shows state, what the key acts as, expiry, and last use, and `--all` the whole
  tenant.
- The commands are under the flag, and each takes `--json`.

## Acceptance

- Both clients send the same calls and print the same output for each command, option, and refusal, the lifetime refusal
  naming the longest allowed (`fleet-cli:slice`).
- A key ten days from expiry prints as expiring soon (`fleet-cli:slice`).
- On a hub with sign-in off each command says that keys need sign-in (`fleet-cli:slice`).
- With the flag off each exits 1 naming it (`blizzard:component-test-scoped`, `fleet-cli:slice`).
- The command surface matches its document (`blizzard:cli-contract`, `blizzard:contract-drift`).

## Out of scope

- `--install`, which `cli-install-key` adds.
