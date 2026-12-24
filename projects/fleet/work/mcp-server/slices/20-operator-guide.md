---
name: operator-guide
depends-on:
  - connections-board
  - connection-commands
  - tool-call-spans
---

# The operator's guide to connecting an assistant

Documents the capability for the operator who turns it on and the person who connects. Covers
`decision:mcp-server/hub-on-the-internet` and the limits that `product:choose-identity` leaves to the person's judgment.

## Change

- `docs/deployment/` gains a page on outside assistants: turning it on, that the hub has to be on the internet at its
  `public_url`, directly or behind a proxy, and the port and time limits an assistant needs.
- It gives the `[mcp]` key, and when a proxy has to be in `trusted_proxies`.
- It says how to connect, that the site an assistant's access goes to may not carry the assistant's own name, why to
  choose an identity over oneself for an assistant that reads what strangers write, what each tool does and needs, and
  how to see, end, and trace a connection.
- `docs/deployment/human-auth.md` points to it from its account of sign-in, and the docs index lists it.

## Acceptance

- Every key, command, route, and link the page names resolves (`blizzard:docs-references`, `blizzard:pointer-check`),
  and it is formatted (`blizzard:markdown-format`).
- The page's `[mcp]` example loads (`blizzard:unit-test-scoped`).
