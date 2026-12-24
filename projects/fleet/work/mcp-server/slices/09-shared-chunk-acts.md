---
name: shared-chunk-acts
depends-on:
  - epic:access-model
code:
  - blizzard/src/winter_fleet/hub/api/chunks.py::promote_chunk
  - blizzard/src/winter_fleet/hub/api/chunks.py::paused
  - blizzard/src/winter_fleet/hub/api/chunks.py::resumed
  - blizzard/src/winter_fleet/hub/api/chunks.py::stop_chunk
  - blizzard/src/winter_fleet/hub/api/chunks.py::complete_chunk
  - blizzard/src/winter_fleet/hub/api/chunks.py::requeue_chunk
  - blizzard/src/winter_fleet/hub/api/chunks.py::restart_chunk
---

# One function per act on a chunk

Takes each chunk act out of its board route, so that a route and a tool run the same code (`run` in
[Tools](../spec.md#tools)). Pausing and resuming already have this shape for the board and the fleet. Prepares
`product:work-tools`, and changes no behaviour.

## Change

- Promote, pause, resume, stop, complete, requeue, and restart each have one function that takes the `Principal` and the
  act's input, resolves the chunk, acts, publishes the live events, and turns a domain refusal into its problem.
- The board's routes call them and keep only what is HTTP's. The fleet's pause and resume go on sharing theirs.

## Acceptance

- The existing route tests of the seven acts pass unchanged, their refusals and live events included
  (`blizzard:component-test-scoped`).
- Neither the API nor the event stream changes (`blizzard:openapi-drift`, `blizzard:sse-contract`).
- Layering and size rules hold (`blizzard:import-boundaries`, `blizzard:structural-gate`).
