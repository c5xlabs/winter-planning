---
name: token-endpoint
depends-on:
  - public-listener
  - approval-decision
code:
  - blizzard/src/winter_fleet/hub/auth/pkce.py::Pkce
---

# Exchanging a code and renewing

Adds `POST /oauth/token` ([Tokens](../spec.md#tokens)): the code becomes a connection and its first pair, and a refresh
token becomes the next. Delivers `engineering:connection-token-renewal`, the token part of
`engineering:standard-mcp-authorization`, and the endurance of `product:standing-connection`
(`decision:mcp-server/idle-connections`).

## Change

- A code is checked before it is spent, then spent and judged again as the approver and the identity stand now, in one
  unit with the connection it creates.
- A code presented a second time ends the connection the first made.
- A renewal replaces the refresh token. A replaced one is honoured for 60 s, and after that ends the connection.
- Access tokens are deleted 30 days after they expire. Refresh tokens stay until their connection ends.

## Acceptance

- A wrong verifier, client, redirect URI, or resource leaves the code usable (`blizzard:component-test-scoped`).
- An approver removed, or an identity raised above them, between approval and exchange gets `invalid_grant` and no
  connection (`blizzard:component-test-scoped`).
- Two renewals with one token inside 60 s both yield pairs that work; the same token after 60 s ends the connection with
  cause `token-reused` (`blizzard:component-test-scoped`).
- Concurrent exchanges of one code make at most one connection, on SQLite and on Postgres
  (`blizzard:component-test-scoped`, `blizzard:postgres-uow-concurrency`).
- A replaced refresh token is still recognized after its pair's access tokens have been deleted
  (`blizzard:component-test-scoped`).
- A connection idle for six months renews (`blizzard:component-test-scoped`).
- The contract matches (`blizzard:openapi-drift`).
