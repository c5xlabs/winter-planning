---
name: agent-principal
external: github:c5xlabs/winter-fleet#3127
depends-on:
  - step-tokens
code:
  - blizzard/src/winter_fleet/hub/api/auth_session.py::PresentedSession
  - blizzard/src/winter_fleet/hub/api/auth_session.py::resolve_identity
  - blizzard/src/winter_fleet/hub/api/auth_session.py::TenantBoundAdmitting
---

# Let a step token act on the hub

Resolves a `wfw_` token to an agent's `Principal`, so each act it makes passes the one check a member's does
(`engineering:checked-at-the-hub`). Delivers `product:run-modes`, `product:no-reserved-acts`, and the record in
`product:attributed-acts`; shaped by `decision:agent-access/no-reserved-acts`. Spec
[Runner and hub](../spec.md#runner-and-hub) and [Data](../spec.md#data).

## Change

- A `wfw_` bearer is resolved before `auth.mode` and the cookie are read. It is accepted while its visit is open, its
  route stands, and it has not expired; otherwise the answer is `401 step-ended`.
- `Agent` joins the kinds of `via`. The principal carries the grant's person, identity, reach, and hub permissions, and
  acts in its own tenant only.
- A hub-level route accepts the token when its hub permissions allow the verb.
- `access-model`'s rule against changing one's own grant covers the identity the agent runs as.
- Each act is recorded with `via` `agent`, the chunk's id, the node's name, the identity if any, and the person. Work
  the agent queues answers to that person.
- A member's session, a runner's credential, and an unauthenticated request resolve as they do today.

## Acceptance

- On behalf of a `blizzard` admin a token adds a scope to `blizzard`. As an identity holding `contributor` there it is
  refused a configuration change with the verb named, and `winter` answers as a project that does not exist
  (`blizzard:component-test-scoped`).
- An identity holding `admin` across the tenant adds a project, and one holding `user:manage` makes a member a
  contributor; the act names the agent, the identity, the work, and the person (`blizzard:component-test-scoped`).
- On behalf of a hub administrator a token creates a tenant, and on behalf of anyone else it is refused; no token acts
  in a second tenant (`blizzard:component-test-scoped`).
- An agent is refused a change to its own identity's grant or role (`blizzard:component-test-scoped`).
- The token answers `401 step-ended` once its visit ends, its route is released, or it lapses
  (`blizzard:component-test-scoped`).
- With sign-in off, the token is an agent whose person is `operator`, narrowed by its identity, never the operator
  itself (`blizzard:component-test-scoped`).
- A chunk an agent ingests answers to the agent's person (`blizzard:component-test-scoped`).

## Out of scope

- Creating access keys: `key-boundary`. Approving connections: `epic:mcp-server`.
