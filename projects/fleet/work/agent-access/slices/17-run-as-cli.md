---
name: run-as-cli
depends-on:
  - run-as-chunks
  - run-as-cadences
code:
  - blizzard/src/blizzard/hub/cli/chunk.py::chunk_ingest
  - blizzard/src/blizzard/hub/cli/cadence.py::cadence_create
  - blizzard/src/blizzard/hub/cli/routine.py::routine_run
  - blizzard/src/blizzard/hub/cli/item.py::item_create
  - blizzard/projects/hub-cli/src/submit.rs::run
  - blizzard/projects/hub-cli/src/automation/cadence.rs::cadence_fields
---

# `--run-as` on the command line

Adds the choice to the commands that queue work or write a cadence, in both hub CLIs, and shows it in their detail.
Delivers the CLI's part of `product:run-as-chosen`. Spec [Choosing and showing](../spec.md#choosing-and-showing).

## Change

- `chunk ingest`, `chunk set`, `item create`, `routine run`, `cadence create`, and `cadence edit` take
  `--run-as builder | person | NAME`.
- An identity called `builder` or `person` is named by its id.
- `chunk get` and `cadence get` show what the work runs as.
- While `agent-access` is off, the option is listed in `--help` as not yet on, and giving it exits 1.

## Acceptance

- Each command sends the choice it was given, and without the option sends none, in both CLIs
  (`blizzard:component-test-scoped`, `fleet-cli:slice`).
- An unknown name exits with the names the caller may choose, and a refusal prints the verb and the area
  (`blizzard:component-test-scoped`, `fleet-cli:slice`).
- The commands' contract files are regenerated and additive (`blizzard:cli-contract`, `blizzard:compat`).
