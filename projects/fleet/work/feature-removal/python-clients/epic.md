---
epic: feature-removal/python-clients
external: github:paul-gross/blizzard#2837
refinement: outline
status: planned
---

# The Python clients go

Part of `initiative:feature-removal`; its requirements are inline below.

## The problem

An operator can talk to a running hub or runner with two sets of commands that do the same thing: `blizzard hub` and
`blizzard runner`, and the `winter hub` and `winter runner` that replaced them. The older set only prints a notice
saying so. Whoever changes a command has to keep both in step, and the old `blizzard` command names cannot go while they
are the only way in to a client nobody should use.

## The outcome

`winter hub` and `winter runner` are the only way to talk to a running hub or runner. The `blizzard`, `blizzard-hub` and
`blizzard-runner` commands go in the same release: `winter-fleet` already carries what sets up, repairs, or inspects a
machine's own hub or runner.

## What this epic is not

- The warning before removal, which `epic:winter-rebrand/client-adoption` gives.
- A removal of anything that works on a stopped host. Setting a runner's token before the host first starts, or adding a
  workspace while it is down, has no `winter runner` equivalent; `winter-fleet runner` keeps those uses.

## Depends on

- `epic:winter-rebrand/client-adoption`, shipped in an earlier release, so the notice came first.
- `epic:winter-rebrand/product-identity`, so the board, help, and guides no longer tell anyone to run a removed command.
- `epic:winter-rebrand/python-package`, shipped in an earlier release, so `winter-fleet` came first.

## Requirements

### One client for a running service (product:python-clients-removed)

Once removed, an old command against a running hub or runner is refused rather than half-working.

Acceptance:

- A removed command fails with a message that names its `winter hub` or `winter runner` replacement.
- The release notes list every removed command with its replacement.
- Nothing the fleet still issues, including work on graphs minted before the switch, calls a removed command.

### A stopped host stays manageable (product:stopped-host-kept)

An operator whose runner host is down can still do everything to it that they could before.

Acceptance:

- On a stopped host, adding or retiring a runner, setting its token, running a single tick, installing or clearing a
  prompt, and managing workspaces and subscriptions all work as before.
- Run against a running host, the same commands name their `winter runner` replacement and change nothing.
