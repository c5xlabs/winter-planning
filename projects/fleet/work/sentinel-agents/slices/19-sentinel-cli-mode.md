---
name: sentinel-cli-mode
depends-on:
  - epic:agent-access
code:
  - blizzard/projects/hub-cli/src/main.rs::dispatch
  - blizzard/src/blizzard/cli/entry.py::hub
---

# The CLI inside a sentinel

Adds the mode in which both hub CLIs offer only the hub's commands and touch no file. Delivers
`engineering:sentinel-cli` for `product:sentinel-tools`. Spec [runner.md](../spec/runner.md#the-cli-inside-it). Nothing
sets `BLIZZARD_SENTINEL` yet, so no session is changed.

## Change

- With `BLIZZARD_SENTINEL` set, `blizzard hub` and `winter hub` refuse the spec's commands and options, and every option
  or argument that names a local path. A body that comes from a file is read from standard input as `-`.
- `commands.json` marks each parameter that names a path as `path`.
- Each request sends `X-Blizzard-Call`.
- Without the variable nothing changes.

## Acceptance

- Every parameter marked `path` is refused with a path and the file is never opened, over the whole command inventory,
  in both CLIs (`blizzard:unit-test-scoped`, `fleet-cli:slice`).
- A parameter that takes a path and is not marked fails the suite (`blizzard:unit-test-scoped`).
- The refused commands exit non-zero, and neither `keys.json` nor `sessions.json` is opened
  (`blizzard:unit-test-scoped`, `fleet-cli:slice`).
- The command contract is unchanged outside the mode (`blizzard:cli-contract`).
