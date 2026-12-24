---
name: connection-oversight
depends-on:
  - server-switch
  - connection-record
  - token-endpoint
  - epic:access-model
  - epic:access-keys
code:
  - blizzard/src/winter_fleet/hub/auth/memberships.py::TenantMembers
---

# Seeing and ending connections

Adds the routes of spec [Oversight](../spec.md#oversight) and ends a person's connections when they leave. Delivers the
ending and the listing of `product:standing-connection`, and the removal rule of `product:connection-reach`.

## Change

- A person lists and ends their own connections in a tenant; an admin of the tenant lists and ends anyone's.
- Removing a member ends their connections there in the same transaction, and deletes any request they approved and
  nobody has exchanged.
- An identity that a live connection acts as is in use, so it cannot be removed.

## Acceptance

- Ending one connection refuses its access and refresh tokens from the next call, and leaves the identity's other
  connections and keys working (`blizzard:component-test-scoped`).
- A contributor ends their own connection, and gets 404 for another person's, which an admin ends
  (`blizzard:component-test-scoped`).
- A removed member's connections are refused at the next call and stay ended after they return, and a code from before
  the removal is worth nothing (`blizzard:component-test-scoped`).
- An identity is refused removal while a live connection acts as it, and removed once the connection has ended
  (`blizzard:component-test-scoped`).
- A membership removal that fails ends no connection (`blizzard:component-test-scoped`).
- The routes answer as the spec's table says in each state of the flag, `enabled`, and sign-in
  (`blizzard:component-test-scoped`), and their contract is committed (`blizzard:openapi-drift`).
