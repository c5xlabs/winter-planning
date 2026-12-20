---
name: connect-and-work-proof
depends-on:
  - client-registration
  - approval-page
  - token-endpoint
  - reading-tools
  - chunk-control-tools
  - intake-and-answer-tools
  - connection-oversight
---

# The whole path, with a standard client

Proves the flow of spec [Flows](../spec.md#flows) end to end with an MCP client that knows nothing of blizzard, on a hub
with a second listener. Covers `product:connect-by-approval`, `product:connection-reach`, and
`engineering:standard-mcp-authorization` as a whole.

## Change

- The service tier gains a hub profile with sign-in, the flag, `[mcp]`, and both listeners, and an assistant that a spec
  drives: discovery, dynamic registration, the approval through the board's routes, the exchange, and calls.
- The assistant reaches the second listener alone; the person's side reaches the first. The test's client sends the
  public name and connects to loopback.

## Acceptance

- Given the address alone, an assistant the hub has never seen connects, says what is in the `winter` queue, finds an
  escalated chunk and restarts it, and passes an answer to a worker's question (`blizzard:service-test-scoped`).
- A declined approval leaves it with no access (`blizzard:service-test-scoped`).
- Connected in one tenant by a person who belongs to two, it reaches nothing of the other
  (`blizzard:service-test-scoped`).
- It renews across a hub restart, and stops at its next call when its person ends it (`blizzard:service-test-scoped`).

## Out of scope

- An app that identifies itself by a metadata document. The hub will not fetch from a loopback address, so
  `client-metadata-documents` proves that path with the transport faked.
- Connecting a real assistant's account, which takes a hub on the internet and a person signed in to the vendor.
