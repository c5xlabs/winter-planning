---
name: cli-manage-keys
external: github:c5xlabs/winter-fleet#3155
depends-on:
  - key-routes
code:
  - blizzard/tests/fleet-cli/inventory.py::live
  - blizzard/projects/hub-cli/src/main.rs::dispatch
---

# Create, list, and revoke keys from the CLI

Adds `winter hub key create`, `list`, and `revoke` ([CLI](../spec.md#cli)). Delivers the CLI's part of
`product:manage-keys`, `product:key-expiry`, and `product:key-oversight`. The commands are the native client's alone
(`decision:new-client-commands`).

## Change

- The three commands call `key-routes`' API. `--replace` finds the live key of that name; `revoke` takes an id where two
  live keys share a name.
- `create` prints the value once. `list` shows state, what the key acts as, expiry, and last use, and `--all` the whole
  tenant.
- The commands are under the flag, and each takes `--json`.

## Acceptance

- Each command and option makes the call the spec names and prints each refusal, the lifetime refusal naming the longest
  allowed (`fleet-cli:slice`).
- A key ten days from expiry prints as expiring soon (`fleet-cli:slice`).
- On a hub with sign-in off each command says that keys need sign-in (`fleet-cli:slice`).
- With the flag off each exits 1 naming it (`fleet-cli:slice`).
- The Python client's contract is unchanged, and the change note names the flag (`blizzard:cli-contract`,
  `blizzard:change-notes`).

## Out of scope

- `--install`, which `cli-install-key` adds.
