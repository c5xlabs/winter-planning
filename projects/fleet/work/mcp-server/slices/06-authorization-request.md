---
name: authorization-request
depends-on:
  - server-switch
  - public-listener
  - client-metadata-documents
code:
  - blizzard/src/winter_fleet/hub/api/idp.py::authorize
  - blizzard/src/winter_fleet/foundation/return_to.py::ReturnTo
---

# Discovery and the start of an approval

Tells an assistant where to go and takes the person's browser as far as a pending request
([Discovery](../spec.md#discovery), [Approving](../spec.md#approving)). Delivers the discovery and authorization part of
`engineering:standard-mcp-authorization`, and the sign-in-off answer of `product:connect-by-approval`.

## Change

- The two metadata documents are served, public, at the spec's paths.
- `GET /oauth/authorize`, on the board listener only, makes the spec's checks in order, sends a person who is not signed
  in through the hub's own sign-in and back, and stores a request bound to their session for ten minutes.
- One store revision adds `connection_requests`, global to the hub; rows a day past expiry go when a new one is written.

## Acceptance

- Both documents carry the configured addresses, with the authorization endpoint at the hub's own `public_url`
  (`blizzard:component-test-scoped`).
- An unknown client or a redirect URI that is not the client's gets a page and no redirect. Every other fault gets a
  page with a link back, never an automatic redirect (`blizzard:component-test-scoped`).
- A scope the documents do not list is ignored (`blizzard:component-test-scoped`).
- A person with no session signs in and lands on the same request (`blizzard:service-test-scoped`).
- With sign-in off, the page says that connecting an assistant needs sign-in (`blizzard:component-test-scoped`).
- The eleventh fetch of a metadata document for one person in ten minutes is refused (`blizzard:component-test-scoped`).
- The contracts match (`blizzard:openapi-drift`, `blizzard:store-contract`).
