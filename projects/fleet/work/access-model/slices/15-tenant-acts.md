---
name: tenant-acts
depends-on:
  - chunk-acts
code:
  - blizzard/src/winter_fleet/hub/domain/config/authoring.py::ConfigAuthoring
  - blizzard/src/winter_fleet/hub/auth/memberships.py::TenantMembers
  - blizzard/src/winter_fleet/hub/auth/invitations.py::InvitationService
  - blizzard/src/winter_fleet/hub/domain/cadence/services.py::CadenceLifecycle
  - blizzard/src/winter_fleet/hub/domain/graph/lifecycle.py::GraphLifecycleService
---

# Every changing route records its act

Extends the record of acts to everything else a gate lets someone change, and holds the rule with a census. It completes
[work.md](../spec/work.md) §Acts for `engineering:actors-by-user-id`; the later epics read these rows for what their
agents did.

## Change

- The services behind the garden, routine, cadence, graph, project, link, configuration, runner, host, member, and
  invitation routes take the `Principal` and record their act.
- A configuration file records one act for each record it changes.
- A census fails a mutating gated route whose service records no act.

## Acceptance

- The census passes with no exemption for a route that changes something, and fails a seeded one. Verify with
  `blizzard:unit-test-scoped`.
- One route of each group writes its act with the record's name as it was then, and an applied file writes one per
  changed record and none for the rest. Verify with `blizzard:component-test-scoped`.
