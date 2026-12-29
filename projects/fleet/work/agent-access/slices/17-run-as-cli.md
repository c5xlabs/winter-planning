---
name: run-as-cli
external: github:c5xlabs/winter-fleet#3144
depends-on:
  - run-as-chunks
  - run-as-cadences
code:
  - blizzard/projects/hub-cli/src/submit.rs::run
  - blizzard/projects/hub-cli/src/automation/cadence.rs::cadence_fields
  - blizzard/projects/hub-cli/src/automation/routine.rs::request
  - blizzard/projects/hub-cli/src/queue.rs::detail
  - blizzard/tests/fleet-cli/inventory.py
---

# `--run-as` on the command line

Adds the choice to the commands that queue work or write a cadence, and shows it in their detail. Delivers the CLI's
part of `product:run-as-chosen`, in `winter hub` alone (`decision:new-client-commands`). Spec
[Choosing and showing](../spec.md#choosing-and-showing).

## Change

- `chunk ingest`, `chunk set`, `item create`, `routine run`, `cadence create`, and `cadence edit` take
  `--run-as builder | person | NAME`.
- An identity called `builder` or `person` is named by its id.
- `chunk get` and `cadence get` show what the work runs as.
- While `agent-access` is off, the option is listed in `--help` as not yet on, and giving it exits 1. The native client
  reads the hub's flags for this, as the Python client's option gate does.

## Acceptance

- Each command sends the choice it was given, and without the option sends none (`fleet-cli:slice`).
- An unknown name exits with the names the caller may choose, and a refusal prints the verb and the area
  (`fleet-cli:slice`).
- With the flag off, giving the option sends nothing that writes and exits 1 (`fleet-cli:slice`).
- The parity suite lists the option as the native client's own, and the Python client's contract is unchanged
  (`fleet-cli:slice`, `blizzard:cli-contract`).
