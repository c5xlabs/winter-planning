---
name: member-handover
external: github:c5xlabs/winter-fleet#3119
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
- A hub administrator who is no member removes a person as today, and the work waits for the tenant's admin
  (`decision:access-model/outside-handover`). If they name who takes over they are refused, and nothing is removed.
- Removal ends every grant the person held and their live streams. Cadences are handed over before chunks.

## Acceptance

- An admin removes a member to themselves, and their unfinished chunks and cadences answer to the admin with cause
  `handed-over`; finished chunks stay. Verify with `blizzard:component-test-scoped`.
- A member removed with nobody chosen is handed over afterwards; the counts match what moves. Verify with
  `blizzard:component-test-scoped`.
- A taker who is no admin, or who holds a verb the giver lacks, is refused and nothing is removed. Verify with
  `blizzard:component-test-scoped`.
- A hub administrator who is no member removes a person, the work waits, and a tenant admin hands it over; one who names
  a taker is refused and nobody is removed. Verify with `blizzard:component-test-scoped`.
- A chunk promoted while a handover runs answers to its promoter. Verify with `blizzard:postgres-uow-concurrency`.
- A crash after any batch is finished by running the handover again. Verify with `blizzard:crash-sweep-ci`.
- A cadence that comes due during a handover leaves no chunk with the person who left. Verify with
  `blizzard:component-test-scoped`.
- The schema, the web client, the clients' bound contract, and the change note are current, and the additions are no
  break. Verify with `blizzard:openapi-drift`, `web:client-drift`, `fleet-cli:slice`, `blizzard:compat`, and
  `blizzard:change-notes`.
