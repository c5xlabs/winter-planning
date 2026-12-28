---
name: runner-cannot-serve
external: github:c5xlabs/winter-fleet#3128
depends-on:
  - runner-features
code:
  - blizzard/src/winter_fleet/hub/domain/execution/apply.py::ApplyService
  - blizzard/src/winter_fleet/hub/domain/chunk/model.py::RouteReleaseCause
  - blizzard/src/winter_fleet/hub/api/fleet.py::get_envelope
  - blizzard/src/winter_fleet/wire/chunk.py::ChunkDetail
---

# Let go of a chunk its runner can no longer serve

Covers a chunk whose graph or run-as changes while a runner without `hub-access` holds it. It reuses `access-model`'s
rule for a step that may not start, with its marker for a waiting chunk (`decision:epics-build-on-parts`). Serves
`product:run-as-chosen`. Spec [Which runners may take it](../spec.md#which-runners-may-take-it).

## Change

- At the next step, the chunk is let go, or held beside a shell step, with cause `runner-cannot-serve` in the route's
  release and in the envelope's `409`.
- A held chunk goes on once its runner declares the feature or someone detaches it.
- `ChunkDetail` and `ChunkSummary` carry `awaiting_runner`, and the board and `winter hub` show it as waiting for a
  runner that can give agents access.
- The mock hub can answer the envelope with the new cause (`bzh:wire-change-extends-mock`).
- Waiting for a person keeps its own marker and cause.

## Acceptance

- A chunk moved onto a graph that acts on the hub is let go at its next step, and held when that step or the last one is
  a shell step; both name the cause (`blizzard:component-test-scoped`).
- A held chunk starts after its runner registers with the feature, and after a detach another runner can claim it
  (`blizzard:component-test-scoped`).
- A runner of the previous release keeps its binding on the `409` and asks again (`blizzard:service-test-scoped`).
- The card and the detail show the runner wait, and neither says it waits for a person (`web:unit-test-scoped`,
  `web:story-render`).
- The contract documents, web client, and mock agree (`blizzard:openapi-drift`, `blizzard:contract-drift`,
  `web:client-drift`, `blizzard-mock:unit-test-scoped`).
