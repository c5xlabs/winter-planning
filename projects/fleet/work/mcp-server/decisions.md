# Outside agents through MCP decisions

## What a connection's tokens begin with (decision:mcp-server/token-prefix)

**Open.** Access and refresh tokens open with `bza_` and `bzr_`, after the product's former name, as a key's `bzk_` and
an agent's `bzw_` do. Secret scanners are told the prefix, so changing it after a release leaves old tokens unfound. The
recommendation is one change for all four before any is issued: `wfa_`, `wfr_`, `wfk_`, and `wfw_`. It blocks
[connection-record](./slices/03-connection-record.md). **Decider:** product owner.

## Whether the second listener is in the first version (decision:mcp-server/first-listener)

**Open.** The second listener serves a hub kept on a private network. A hub already on the internet needs none, and the
approval page and sign-in are there anyway. The recommendation is to leave it for later: that drops
[public-listener](./slices/02-public-listener.md), the `listen` key, and the marking of public routes, and leaves a hub
on a private network without hosted assistants until it lands. **Decider:** product owner.

## The hub serves MCP (decision:mcp-server/served-by-the-hub)

**Decider:** engineering

The hub process serves MCP, rather than a process beside it. A separate one would have to hold each caller's credential,
or one of its own that can act as anybody, and would be another thing for an operator to deploy and keep in step.

## How an app registers (decision:mcp-server/client-registration)

**Decider:** engineering

The hub accepts both client ID metadata documents and dynamic registration. The specification prefers the first and
deprecates the second, but the Grok consumer app does not document which it uses, and an assistant the hub turns away at
this step cannot be connected at all.

## Reaching a hub on a private network (decision:mcp-server/public-listener)

**Decider:** engineering

A hosted assistant calls from its own company's servers, so some part of the hub has to be on the internet. A second,
optional listener serves only what the assistant calls, so a hub on a Tailscale network publishes that one port, with
Tailscale Funnel or a proxy of its own, and its board, its sign-in, and the approval page stay private.

## Unfinished work stays behind a flag (decision:mcp-server/rollout-flag)

**Decider:** engineering

The epic lands behind one hub flag, `mcp-server`, beside `[mcp] enabled`. `enabled` is a supported key an operator may
set in any release that carries it, so it cannot also mean that the work behind it is unfinished: a release cut between
two slices would offer a half-built server. Once the flag is on and retired, `enabled` alone decides.

## Which apps may ask (decision:mcp-server/admitted-apps)

**Decider:** product owner

Any app may ask, with no list of admitted ones. An app gains nothing until a signed-in person approves it and chooses
its reach, so a list would add a step to every new assistant without being what protects the hub.

## Connections nobody uses (decision:mcp-server/idle-connections)

**Decider:** product owner

A connection does not end for lack of use. Its person can see when it was last used and end it themselves, and an
assistant needed only now and then should still be connected when it is needed.

## The first tools (decision:mcp-server/first-tools)

**Decider:** product owner

The first version's tools change work as well as read it: they move chunks along, and read and answer questions. The
operator wants an assistant that keeps the factory moving, which one that only reads cannot do. Configuration can wait,
because it changes seldom and the board and CLI already cover it.

## Who a connected assistant is (decision:mcp-server/connection-identity)

**Decider:** product owner

The person approving a connection chooses what it acts as, and an automation identity is offered ahead of their own
access. An assistant that reads what strangers write should not hold its owner's whole authority merely because its
owner connected it.
