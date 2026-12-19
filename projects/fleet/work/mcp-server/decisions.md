# Outside agents through MCP decisions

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
