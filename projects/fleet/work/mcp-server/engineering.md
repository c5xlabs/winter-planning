# Outside agents through MCP engineering

Engineering for `epic:mcp-server`.

## What already holds

- **The hub already signs people in for its own clients.** Its authorize endpoint redirects through the configured
  provider and, for the CLI, exchanges a one-time code under PKCE for a session. It accepts only the built-in CLI and
  registered runners and hosts, and has no approval page. (Blizzard `src/blizzard/hub/api/idp.py`)
- **A runner's sign-in token is not a hub credential.** It tells the runner who a person is and expires after 60
  seconds. It must not become the token an outside app calls the hub with. (Blizzard `src/blizzard/hub/api/idp.py`)

## Brief requirements

- engineering:standard-mcp-authorization — Discovery, authorization, and token exchange follow the MCP authorization
  specification, with no client-specific path. Serves `product:connect-by-approval`.
- engineering:connection-token-bound — An access token names one connection and is accepted only by the hub that issued
  it. Serves `product:connection-reach`.
- engineering:connection-token-renewal — Access tokens live at most one hour, and each renewal replaces the refresh
  token; reuse of a replaced one ends the connection, except a retry moments after the renewal, whose reply may have
  been lost, and disuse never does. Serves `product:standing-connection`.
- engineering:connection-one-check — Every tool call passes `engineering:access-model/one-check`; filtering the tool
  list is never the control. Serves `product:connection-reach`.
- engineering:tool-call-spans — Each tool call is a span with the tool's name, the connection's id, and the outcome,
  never its arguments or result. It is always kept, since the 1% default for requests outside a step would lose nearly
  all of them, and it starts its own trace whatever trace context the assistant sends.

## Open questions

- **Engineering:** Whether the hub serves MCP itself or a separate process does, and how that process would hold a
  caller's credential.
- **Engineering:** Whether the hub supports both ways for an app to register. Grok Bot is reported to use dynamic client
  registration, which the specification deprecates in favor of client ID metadata documents.
- **Engineering:** Whether a hub that is only on a Tailscale network can serve a hosted assistant, which calls from
  outside that network, or whether it has to be opened to the internet, such as through Tailscale Funnel.
