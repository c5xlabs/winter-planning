---
name: approval-decision
depends-on:
  - connection-record
  - authorization-request
  - epic:access-model
---

# Deciding a connection request

Adds the routes the approval page reads and sends ([Approving](../spec.md#approving)). Delivers the rules of
`product:choose-identity` and of `product:people-approve-connections`, which `decision:access-keys/people-create-keys`
sets for every caller that is not a signed-in person.

## Change

- A signed-in person reads a request bound to their session: the app, the site its access goes to, and what they may
  choose in each of their tenants.
- They approve it as an identity they may use, as a new identity created in the same transaction, or as themselves; or
  they deny it. Either answer carries the address to return to, and an approval a code that lasts 60 s.
- A request is decided once. A key, a connection, or an agent is refused, whatever its role.

## Acceptance

- A contributor is offered no identity that holds `admin`, and naming one is refused (`blizzard:component-test-scoped`).
- Approving with a new `grok-bot` as `guest` in `winter` creates both or, when the role is refused, neither
  (`blizzard:component-test-scoped`).
- A person in two tenants sees the choices of each, and the approval names one (`blizzard:component-test-scoped`).
- Another session gets 404, a second decision 409, another `Origin` a refusal, and a caller with `admin` that is not a
  session a refusal (`blizzard:component-test-scoped`).
- A denial returns `access_denied` and leaves nothing to exchange (`blizzard:component-test-scoped`).
- The contract matches (`blizzard:openapi-drift`).
