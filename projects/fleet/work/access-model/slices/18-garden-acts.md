---
name: garden-acts
external: github:c5xlabs/winter-fleet#3072
depends-on:
  - chunk-acts
code:
  - blizzard/src/winter_fleet/hub/domain/cadence/services.py::CadenceLifecycle
---

# Who changed the garden

Records who changed a finding, a proposal, a routine, a scope, or a cadence. It delivers `product:acts-by-person` for
the garden ([work.md](../spec/work.md) §Acts).

## Change

- The services behind those routes take the `Principal` and record their act. What a cadence mints by itself is no act.
- A routine's run and an accepted proposal record one act each, naming the routine or the proposal and the chunk it
  mints, so that chunk's acts begin with it. `chunk-acts` leaves both without one.

## Acceptance

- Each kind of record writes its act with its name as it was then; a change that changes nothing writes none. Verify
  with `blizzard:component-test-scoped`.
- The acts of a chunk that a routine's run or an accepted proposal minted show who ran or accepted it. Verify with
  `blizzard:component-test-scoped`.
