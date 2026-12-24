---
name: mcp-endpoint
depends-on:
  - server-switch
  - public-listener
  - connection-record
code:
  - blizzard/src/winter_fleet/hub/app.py::lifespan
  - blizzard/src/winter_fleet/hub/app.py::create_app
  - blizzard/src/winter_fleet/hub/api/trace_continuation.py::TraceGatedFastAPI
---

# The MCP endpoint and its first tool

Serves `POST /mcp` and the seam every tool is declared through, with `list_chunks` to prove it
([Routes](../spec.md#routes), [Tools](../spec.md#tools)). Delivers `engineering:connection-one-check` and the judging of
`product:connection-reach`. The hub process serves it itself (`decision:mcp-server/served-by-the-hub`).

## Change

- The hub gains the `mcp` SDK, in its stateless plain-JSON mode, run inside the app's lifespan and limited to the host
  and origin of `public_url`.
- Each call resolves its token to a connection's `Principal`. Without a live one it answers the 401 challenge of
  [Discovery](../spec.md#discovery). No other route accepts the token.
- A tool declares its verb, how its area is found, whether it only reads, whether it destroys, and the function it runs.
  `tools/list` offers those whose verb the reach holds, in the spec's order and with its cache hints; `tools/call`
  passes the one check whether or not the tool was offered.
- Results are structured and capped at 32 KiB, and a refusal carries the problem's own detail.
- The census of gated routes counts each tool as a route, and exempts `/mcp` by name.

## Acceptance

- A client of the current revision and one that opens with `initialize` both list and call
  (`blizzard:component-test-scoped`).
- A connection as `guest` in `winter` lists `winter`'s chunks, and never sees or is told of `blizzard`'s
  (`blizzard:component-test-scoped`).
- A test tool that changes something is not offered to that connection, and a call to it is refused naming the verb and
  the area (`blizzard:component-test-scoped`).
- A missing, expired, or ended token is challenged, as is a live one with sign-in off; a foreign `Origin` gets 403;
  `GET` and `DELETE` get 405 (`blizzard:component-test-scoped`).
- The token is refused 401 at `/api/me`, at the event stream, and at every other tenant route the census lists
  (`blizzard:component-test-scoped`).
- An undeclared or doubly gated tool fails the census (`blizzard:unit-test-scoped`).
- The built wheel serves the endpoint with its declared dependencies (`blizzard:wheel-smoke`).
