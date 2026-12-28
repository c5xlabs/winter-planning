---
name: run-as-cadences
external: github:c5xlabs/winter-fleet#3128
depends-on:
  - run-as-chunks
code:
  - blizzard/src/winter_fleet/hub/domain/cadence/services.py::CadenceAuthoring
  - blizzard/src/winter_fleet/hub/domain/cadence/mint.py::CadenceMint
  - blizzard/src/winter_fleet/hub/api/cadences.py::edit_cadence
  - blizzard/src/winter_fleet/hub/api/cadences.py::create_project_cadence
  - blizzard/src/winter_fleet/hub/domain/config/authoring.py::ConfigAuthoring
  - blizzard/src/winter_fleet/wire/cadence.py::CadenceDocument
  - blizzard/src/winter_fleet/wire/cadence.py::CadenceView
---

# Choose what a cadence runs as

Gives a cadence a run-as, through its routes and a configuration file, and hands it to each chunk the cadence mints.
Delivers the hub's part of `product:run-as-chosen` for cadences. Spec
[Choosing and showing](../spec.md#choosing-and-showing) and [Domain](../spec.md#domain).

## Change

- Creating and editing a cadence accept `run_as`, with the refusal `run-as-chunks` gives.
- `cadences[].run_as` in a configuration file does the same, naming an identity by its name, judged against whoever
  applies the file.
- Each chunk the cadence mints is given the cadence's value at the mint.
- `CadenceView` carries `run_as` and `run_as_editable`.
- While `agent-access` is off, the field is ignored, and the file's key is read as absent with a warning.

## Acceptance

- A cadence set to run as `blizzard-gardener` mints its next chunk with it, and a later change reaches the chunk minted
  after it and no earlier one (`blizzard:component-test-scoped`).
- A caller who does not cover the choice is refused by the route and by the file's apply, which then writes nothing
  (`blizzard:component-test-scoped`).
- A file naming an unknown identity is refused at its line, and exporting a tenant writes the identity's name
  (`blizzard:component-test-scoped`).
- The contract documents are regenerated and additive (`blizzard:openapi-drift`, `blizzard:config-contract`,
  `web:client-drift`, `blizzard:compat`).
