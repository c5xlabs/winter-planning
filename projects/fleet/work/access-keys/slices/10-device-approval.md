---
name: device-approval
external: github:c5xlabs/winter-fleet#3142
depends-on:
  - device-requests
  - key-routes
code:
  - blizzard/src/winter_fleet/hub/auth/service.py::AuthService.mint_session
  - blizzard/src/winter_fleet/hub/auth/memberships.py::TenantMembers.change
---

# A person decides a code

Adds the person's half of [Approving by code](../spec.md#approving-by-code), and issues what was approved at the
machine's next poll ([the flow](../spec.md#a-code-from-request-to-credential)). Delivers the hub's part of
`product:approve-by-code` and the entry limit of `engineering:standard-device-grant`.

## Change

- Lookup, approval, and denial answer a session cookie whose `Origin` is the hub's own, and nothing else.
- Approval stores a sign-in or a key's settings, judged by `creation_refusal`. The redeeming poll judges again, creates
  the session or key, and marks the request used, in one unit. A key's act names the approver.
- Failed entries are counted per person and per client address.
- Ending a membership also denies the codes its person approved for a key in that tenant and nobody has redeemed, in the
  same transaction.

## Acceptance

- An approval as a sign-in gives the poll a working session, and one for a key limited to `guest` in `winter` gives a
  key that reads `winter` and nothing else (`blizzard:component-test-scoped`).
- The lookup answers the machine's name, its address, and when it asked. Case and the dash are ignored
  (`blizzard:component-test-scoped`).
- A denied request polls `access_denied`, a used one `invalid_grant`, and a code of any dead kind looks up as
  `404 no-such-code` (`blizzard:component-test-scoped`).
- An approver who loses the role before the poll yields `access_denied` naming the refusal, and no key. One removed from
  the tenant yields none even after returning (`blizzard:component-test-scoped`).
- The eleventh failed entry by one person, and the thirty-first from one address, answer 429 within the 10 minutes
  (`blizzard:component-test-scoped`).
- A key, a bearer session, and a foreign `Origin` are each refused all three routes (`blizzard:component-test-scoped`).
- Two polls that redeem one request at once issue one credential (`blizzard:postgres-uow-concurrency`).
- The act that creates the key names the approver, `via` their session (`blizzard:component-test-scoped`).
- The documents match, and the change note names the flag (`blizzard:openapi-drift`, `web:client-drift`,
  `fleet-cli:slice`, `blizzard:change-notes`).
