---
name: sentinel-cli-mode
depends-on:
  - epic:agent-access
code:
  - blizzard/projects/hub-cli/src/main.rs::dispatch
  - blizzard/projects/hub-cli/commands.json
  - blizzard/tests/fleet-cli/inventory.py
---

# The CLI inside a sentinel

Adds the mode in which `winter hub` offers only the hub's commands and touches no file. Delivers
`engineering:sentinel-cli` for `product:sentinel-tools`. Spec [runner.md](../spec/runner.md#the-cli-inside-it). Nothing
sets `WH_SENTINEL` yet, so no session is changed.

## Change

- With `WH_SENTINEL` set, `winter hub` refuses the spec's commands and options, and every option or argument that names
  a local path. A body that comes from a file is read from standard input as `-`.
- `commands.json` gives every parameter that names a path the kind `file`, which only some have today.
- Each request sends `X-Winter-Call`.
- Without the variable nothing changes.

## Acceptance

- Every parameter of kind `file` is refused with a path and the file is never opened, over the whole command inventory
  (`fleet-cli:slice`).
- A parameter that takes a path and is not marked fails the suite (`fleet-cli:slice`).
- The refused commands exit non-zero, and no stored session or key is opened (`fleet-cli:slice`).
- Outside the mode the client's commands, options, and requests are unchanged (`fleet-cli:slice`, `fleet-cli:full`).
