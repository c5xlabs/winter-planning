---
name: client-metadata-documents
---

# Reading an app's metadata document

Adds `client_of` for an app named by an `https` URL, and the `oauth_clients` table it caches in
([Registering an app](../spec.md#registering-an-app), [Data](../spec.md#data)). It is half of
`decision:mcp-server/client-registration`, and nothing calls it yet. The hub fetches an address a stranger chose, so the
fetch rules are the substance of the change.

## Change

- The hub fetches, checks, and caches a metadata document by the spec's rules: the addresses it may connect to, the time
  and size limits, the required fields, and how long a good copy serves.
- Redirect URIs are kept, dropped, and compared by the spec's one rule, which registration will use too.
- One store revision adds `oauth_clients`, global to the hub.

## Acceptance

- Each rejected case has its own test with the transport faked: a bad URL, a host that resolves to any address that is
  not global unicast, a redirect, a slow answer, an oversized one, the wrong type, a different `client_id`, and a client
  whose stated methods leave out `none`. One that states no method is accepted (`blizzard:unit-test-scoped`).
- The connection goes to the address that was checked, when the name resolves differently a second time
  (`blizzard:unit-test-scoped`).
- The cache keeps its bounds, does not hold a failure, and serves a last good copy for at most 24 hours more
  (`blizzard:component-test-scoped`).
- The store contract matches (`blizzard:store-contract`).
