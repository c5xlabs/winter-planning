---
name: verb-vocabulary
external: github:c5xlabs/winter-fleet#2986
code:
  - blizzard/src/winter_fleet/auth_core/__init__.py::Permission
  - blizzard/src/winter_fleet/hub/auth/permissions.py::ROLE_PERMISSIONS
  - blizzard/src/winter_fleet/hub/auth/permissions.py::HUB_PERMISSIONS
---

# The verb vocabulary

Adds the five verbs that divide today's broad ones, and says of every verb what it allows and where it can be held. It
delivers the fixed set of `product:verbs` ([reach.md](../spec/reach.md) §Domain) and the `GET /verbs` row of
[surfaces.md](../spec/surfaces.md) §HTTP. The set is Winter Fleet's own (`decision:access-model/verb-set`).

## Change

- `Permission` gains `garden:triage`, `routine:edit`, `cadence:edit`, `link:edit`, and `project:edit`. `TENANT_ONLY`,
  `PROJECT_VERBS`, and `VERB_HELP` cover all nineteen tenant verbs.
- `admin` gains all five and `contributor` gains `garden:triage`, so `GET /me` lists them.
- `GET /verbs` answers each verb, its help, and where it can be held.
- No route asks for a new verb yet, so nobody gains or loses an act.

## Acceptance

- Every tenant verb is in exactly one of `TENANT_ONLY` and `PROJECT_VERBS`, has help, and the role bundles match the
  table of `product:roles`. Verify with `blizzard:unit-test-scoped`.
- `GET /verbs` answers nineteen rows to a guest, and no hub-level permission is among them. Verify with
  `blizzard:component-test-scoped`.
- The HTTP schema and the generated web client are current, and the additions are no break. Verify with
  `blizzard:openapi-drift`, `web:client-drift`, and `blizzard:compat`.
- The change note passes. Verify with `blizzard:change-notes`.
