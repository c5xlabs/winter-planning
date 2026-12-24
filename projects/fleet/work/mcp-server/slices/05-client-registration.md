---
name: client-registration
depends-on:
  - server-switch
  - public-listener
  - connection-record
  - client-metadata-documents
code:
  - blizzard/src/winter_fleet/hub/auth/throttle.py::IpThrottle
---

# Registering an app dynamically

Adds `POST /oauth/register` ([Registering an app](../spec.md#registering-an-app)), the other half of
`decision:mcp-server/client-registration`. Any app may register, and gains nothing by it
(`decision:mcp-server/admitted-apps`).

## Change

- The route, marked public and behind the flag, stores a registration and answers it as RFC 7591 says.
- `client_of` resolves a registered id beside a document's URL.
- Registrations are throttled per client address. One that has never had a connection is deleted after 24 hours, when
  the next arrives.

## Acceptance

- A registration with one usable redirect URI among others is accepted with that one, and one with none is refused
  `invalid_redirect_uri` (`blizzard:component-test-scoped`).
- The eleventh registration in a burst from one address is answered 429, and another address is not
  (`blizzard:component-test-scoped`).
- A stale registration goes, and one of the same age with a connection stays (`blizzard:component-test-scoped`).
- The route answers as the spec's table says with the flag off and with `enabled = false`
  (`blizzard:component-test-scoped`), and its contract is committed (`blizzard:openapi-drift`).
