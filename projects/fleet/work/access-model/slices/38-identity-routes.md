---
name: identity-routes
depends-on:
  - role-routes
---

# Automation identities

Adds named holders of one role in one area. It delivers `product:automation-identities` and `product:one-grant-shape`
through the API from [reach.md](../spec/reach.md) §Granting, [store.md](../spec/store.md) §Tables, and the identity rows
of [surfaces.md](../spec/surfaces.md) §HTTP. What acts as an identity comes with `epic:access-keys`, `epic:mcp-server`,
and `epic:agent-access`. The routes that change one are behind `project-access`.

## Change

- A revision adds `automation_identities`. An identity can be created, renamed, regranted, moved to another area, and
  removed.
- Its grant reads as a member's does: a role and an area.
- Each change takes `user:manage` in the areas it touches and every verb of the role there, for the grant it has and the
  one it would get.
- Removing one that something still acts as is refused, naming each user (`assume:identity-in-use`). Each later epic
  adds its own kind to that list.

## Acceptance

- `blizzard`'s admin creates `blizzard-gardener` as `contributor` there, narrows it, and removes it; a contributor is
  refused creating or changing one that holds `admin`. Verify with `blizzard:component-test-scoped`.
- A project's manager lists only that project's identities, and `usable` says whether the caller may set something to
  act as each. Verify with `blizzard:component-test-scoped`.
- A use registered by a test refuses the removal and is named. Verify with `blizzard:component-test-scoped`.
- The store contract is current. Verify with `blizzard:store-contract`.
- The schema, the web client, the clients' bound contract, and the change note are current, and the additions are no
  break. Verify with `blizzard:openapi-drift`, `web:client-drift`, `fleet-cli:slice`, `blizzard:compat`, and
  `blizzard:change-notes`.
