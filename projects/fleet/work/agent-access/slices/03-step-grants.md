---
name: step-grants
external: github:c5xlabs/winter-fleet#3122
depends-on:
  - acts-on-hub-nodes
  - run-as-record
code:
  - blizzard/src/winter_fleet/hub/domain/execution/claim.py::ClaimAdmission
  - blizzard/src/winter_fleet/hub/domain/execution/apply.py::ApplyService
---

# Settle a step's access when it starts

Writes a `StepGrant` in the unit that starts a visit, and ends it with the visit. Delivers the hub's record for
`product:scoped-credential` and the start-time bound of `product:bounded-by-queuer`, under
`engineering:access-model/start-time-grant`. Spec [A step's access](../spec.md#a-steps-access). It builds on
access-model's record of a started step and its start check at every place a step starts
(`decision:epics-build-on-parts`).

## Change

- Adds `step_grants`. Every place a step starts writes a grant beside its `step_starts` row, for a node that acts on the
  hub in a chunk not run as a builder, and for nothing else.
- The grant's reach is the person's, met with the identity's if there is one, as both stand in that transaction. Hub
  permissions are kept only on behalf of a hub administrator.
- Such a step is refused when its person has left, even while `access.start_check` is `log`.
- A grant ends with its `step_starts` row; a retry reads the one the visit started with.
- A builder's step starts as it does today, and nothing reads a grant yet.

## Acceptance

- The grant of an identity holding `contributor` in `blizzard`, whose person is an admin there, carries a contributor's
  verbs in `blizzard` and nothing in `winter`; a verb added to the identity that its person lacks is absent, and present
  at the next start once the person is granted it (`blizzard:unit-test-scoped`).
- Each way a step starts writes one grant in the same transaction, and each way a visit ends ends it; a retry after the
  person's demotion keeps the first reach, and the next visit takes the narrower one and still starts
  (`blizzard:component-test-scoped`).
- With `start_check` at `log`, a person who has left starts a builder's step and not one that acts on the hub
  (`blizzard:component-test-scoped`).
- A crash between the writes of a start leaves both rows or neither (`blizzard:crash-sweep-ci`).
- The migration and the store's contract file pass (`blizzard:postgres-migration-fixtures`, `blizzard:store-contract`).
