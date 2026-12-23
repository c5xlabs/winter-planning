---
name: member-handover
depends-on:
  - tenant-acts
  - accountable-record
  - step-starts
  - grant-rules
  - narrowed-stream
code:
  - blizzard/src/winter_fleet/hub/api/members.py::revoke_membership
  - blizzard/src/winter_fleet/hub/auth/memberships.py::TenantMembers
  - blizzard/src/winter_fleet/foundation/events/broker.py::EventBroker
---

# Handing work over

Passes a person's unfinished work to someone else, when they are removed or later. It delivers the hub's half of
`product:handover` from [work.md](../spec/work.md) §Handing work over and the member rows of
[surfaces.md](../spec/surfaces.md) §HTTP. `epic:access-keys`, `epic:mcp-server`, and `epic:sentinel-agents` end or hand
over their own records in the same two functions.

## Change

- `GET /members/{user}/work` counts what answers to a member. `POST /handovers` passes it on.
- Removing a member takes an optional `hand_to`. Without one their work waits, and can be handed over later.
- The taker is a member of the tenant, is an admin of it or the person handing over, and never holds a verb the giver
  lacks.
- Removal ends every grant the person held and their live streams, and withdraws the start of a paused step no runner
  has reported. A lease reported later revives it.

## Acceptance

- An admin removes a member to themselves, and their unfinished chunks and cadences answer to the admin with cause
  `handed-over`; finished chunks stay. Verify with `blizzard:component-test-scoped`.
- A member removed with nobody chosen is handed over afterwards; the counts match what moves. Verify with
  `blizzard:component-test-scoped`.
- A taker who is no admin, or who holds a verb the giver lacks, is refused and nothing is removed. Verify with
  `blizzard:component-test-scoped`.
- A chunk promoted while a handover runs answers to its promoter. Verify with `blizzard:postgres-uow-concurrency`.
- A crash after any batch is finished by running the handover again. Verify with `blizzard:crash-sweep-ci`.
- A withdrawn start begins nothing when the chunk is resumed, and a late report of an earlier lease revives it. Verify
  with `blizzard:component-test-scoped`.
