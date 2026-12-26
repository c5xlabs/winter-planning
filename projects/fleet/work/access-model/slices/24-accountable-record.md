---
name: accountable-record
external: github:c5xlabs/winter-fleet#3075
depends-on:
  - chunk-acts
code:
  - blizzard/src/winter_fleet/hub/domain/chunk/ingest.py::IngestService
  - blizzard/src/winter_fleet/hub/domain/operations/promote.py::PromoteService
  - blizzard/src/winter_fleet/hub/domain/operations/queue.py::GroupService
  - blizzard/src/winter_fleet/hub/domain/cadence/mint.py::CadenceMint
  - blizzard/src/winter_fleet/hub/domain/cadence/services.py::CadenceAuthoring
  - blizzard/src/winter_fleet/hub/domain/garden/runs/run.py::RunService
  - blizzard/src/winter_fleet/hub/domain/garden/proposals/closure.py::GardenProposalClosureService
  - blizzard/src/winter_fleet/hub/domain/work_items/editing.py::WorkItemEditService
---

# The person work answers to

Gives every chunk and cadence a person, written when it is made or promoted. It delivers the rules of
`product:accountable-user` and the carried-over people of `product:carry-over`, from [work.md](../spec/work.md) §Domain
and [store.md](../spec/store.md) §Migration steps 3 and 4.

## Change

- A revision adds `accountable_facts` and gives every existing chunk and cadence a person.
- Ingest, a work item, a routine run, an accepted proposal, promotion, grouping into a promoted chunk, a cadence's
  creation, and a cadence's mint each write the person in their own transaction. Every other act leaves it.
- With sign-in off, the person is always `operator`.
- The `Subject` that acts already use names what a fact is about by kind, so a later epic's automation joins without a
  new table.

## Acceptance

- Each row of the table in [work.md](../spec/work.md) §Domain writes that person and cause, and each act it names as
  writing nothing leaves the person. Verify with `blizzard:component-test-scoped`.
- The migration picks the person by highest role, then longest unbroken membership, then id, and `operator` in a tenant
  with no members. No chunk or cadence is left without one, finished ones included. Verify with
  `blizzard:component-test-scoped` and `blizzard:postgres-migration-fixtures`.
- An upgrade stopped between making the table and filling it, and run again, ends as an unbroken one does, and
  downgrading and upgrading again leaves nothing without a person. Verify with `blizzard:component-test-scoped`.
- A census of the paths that mint a chunk or create a cadence, a configuration file's included, fails one that writes no
  person. Verify with `blizzard:unit-test-scoped`.
- The store contract is current. Verify with `blizzard:store-contract`.
