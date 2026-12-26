---
name: tenant-acts
external: github:c5xlabs/winter-fleet#3073
depends-on:
  - config-acts
  - garden-acts
code:
  - blizzard/src/winter_fleet/hub/auth/memberships.py::TenantMembers
  - blizzard/src/winter_fleet/hub/auth/invitations.py::InvitationService
---

# Every changing route records its act

Records who changed the fleet and its people, and holds every later route to the same. It completes
`product:acts-by-person` for today's routes ([work.md](../spec/work.md) §Acts).

## Change

- The services behind the runner, host, settings, member, and invitation routes take the `Principal` and record their
  act.
- A census fails a route that changes something, under a gate or `member()`, whose service records no act.

## Acceptance

- The census passes with no exemption and fails a seeded route. Verify with `blizzard:unit-test-scoped`.
- One route of each group writes its act with the record's name as it was then. Verify with
  `blizzard:component-test-scoped`.
