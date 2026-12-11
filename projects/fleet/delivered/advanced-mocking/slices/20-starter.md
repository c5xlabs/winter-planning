---
name: starter
external: github:paul-gross/blizzard#2607
depends-on:
  - reset-env
  - shell-people
  - codebase-kind
  - backlog-kind
  - graphs-gardening-kinds
  - runners-kind
  - activity-delivery
  - activity-self
  - activity-usage-events
  - scale-proof
code:
  - blizzard-mock/src/blizzard_mock/mock_data/cli.py::cli
---

# The starter command and library

Builds the `starter` command, the guide, and the manifest of spec
[What it covers](../spec/starter-package.md#what-it-covers), applying the starter library `fixture-document` landed
under `fixtures/starter/` (spec [System](../spec/starter-package.md#system)). It delivers the command bullets of
`product:starter-world`, `product:starter-library`, `product:fixture-composition`, the library half of
`product:realistic-content`, the fresh-env bullet of `product:generated-filler`, and the coverage bullet of
`product:scenario-retirement`, under `decision:advanced-mocking/starter-on-demand`. It lands the `fixture apply` and
`starter` parts of the `store-seeding.md` and `tools.md` rows of spec
[Workspace and harness changes](../spec/starter-package.md#workspace-and-harness-changes), now that every kind applies.

## Change

- `blizzard-mock-data starter --env <name>` runs `reset --env <name>`, then `fixture apply` of `fixtures/starter/`; its
  exit codes are the reset's, then the apply's. Nothing runs it on `winter provision`.
- `fixtures/guide.md` is the guide to writing fixtures: the kinds and their order, keys, references and prefixes, time,
  filler, reconciling, the report, and how to run the scale script `scale-proof` lands.
- The blizzard-mock README and the mock-data README name `starter` and the fixture verbs as live.
- A census that finds each edge state of What it covers through the hub's API, the forge, or the runner store.
- In `blizzard-context`, `tooling/store-seeding.md` loses its "do not reach for `fixture apply`" paragraph and points at
  `fixture apply` and `starter`, and `verification/blizzard/tools.md`'s `tool:mock-data` names the fixture verbs and
  `starter` in place of its stub line.

## Acceptance

- After `starter`, the env's board shows every chunk status, runners online and offline, and a backlog not yet ingested,
  and its runner panel shows a parked ask and an open takeover (`web:manual-board`, `web:manual-panel`).
- The census finds every edge state of What it covers (`blizzard-mock:e2e`); that covers every state `scenario board`
  and `scenario fleet` build, `--stress` included.
- Running `starter` again on an env holding state leaves the same world, and `starter` run twice on one env, with its
  reset between, gives the same generated text, word for word.
- With the env's hub, forge, or runner down, `starter` changes nothing and names the service to bring up.
- The library's shell, graphs, gardening, and backlog files applied to one env give a tenant with all four, and each
  kind's file applies on top of the files its kind depends on.
- No interim refusal remains: a fixture using every field of spec [Domain](../spec/fixture-format.md#domain) applies.
- The applied world passes `blizzard dev check-invariants`, and the library holds no placeholder text.
- `blizzard-context:reference-lint` and `blizzard-context:registry-drift` pass.

## Out of scope

- The build times `guide.md` states: `reference-timings`.
- Removing `scenario`: `scenario-retirement`.
