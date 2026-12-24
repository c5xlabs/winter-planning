---
epic: mcp-server
refinement: final
status: ready
---

# Outside agents through MCP

A standalone epic; its requirements are inline below.

## The problem

`persona:application-architect` already talks to an assistant that lives outside the fleet, such as Grok Bot, Claude, or
ChatGPT. They would like to ask it what the fleet did overnight, or have it watch for a chunk that has stalled. These
assistants reach other products through MCP, the common protocol for giving an agent tools, and Winter Fleet does not
speak it. Connecting one today means installing the CLI wherever the assistant runs and leaving a credential there, on a
computer another company hosts.

The assistant also reads mail, web pages, and messages written by strangers, any of which may try to steer it. Connected
as its owner, it could be talked into anything its owner may do.

## The outcome

The operator adds Winter Fleet to the assistant the way they add any other product, by giving it the hub's address and
approving the connection in their browser. On the approval page they choose who the assistant will be in Winter Fleet.
The page offers an automation identity such as `grok-bot` ahead of the operator's own access
(`decision:mcp-server/connection-identity`), and the operator gives it any role they hold themselves: `guest` in one
project to keep an eye on it, or `contributor` across the tenant to keep the whole factory moving. From then on the
assistant sees and does what that identity may, and nothing else.

Any assistant that speaks MCP can ask, and nothing is connected until a person approves it
(`decision:mcp-server/admitted-apps`). The connection then lasts until the operator ends it. What the assistant does is
on the record as `grok-bot`, answering to the operator who connected it.

## What this epic is not

- The fleet's own standing agents. Those run on the fleet's runners and hold a role alone (`epic:sentinel-agents`); a
  connected assistant runs elsewhere and works beside them.
- A way to run fleet work. Workers and agent-operators keep the credentials the fleet gives them (`epic:agent-access`).
- A second permission model. A connection is limited by the verbs, roles, and areas of `epic:access-model`.
- A way to a hub on a private network. An assistant connects only to a hub on the internet at its public URL
  (`decision:mcp-server/hub-on-the-internet`).
- A guard on the assistant's judgment. Winter Fleet limits what a misled assistant can do, and does not detect that it
  was misled.

## Left for later

- Tools for configuration: graphs, cadences, projects, members, and roles. The CLI and the board cover them meanwhile.
- Telling an assistant when something happens, such as a chunk escalating. Until then it finds out when it asks.

## Depends on

- `epic:access-model`, for the automation identities, roles, and areas a connection is limited by.
- `epic:access-keys`, for standing credentials that act as an identity, and the record and oversight of what they do.
- `epic:agent-access`, for narrowing the events to one assistant.

## Requirements

### Connected from the assistant (product:connect-by-approval)

A person connects an assistant that supports MCP by giving it the hub's address and approving it in the browser, where
they sign in as they always do. They never copy a credential. A hosted assistant calls from its own company's servers,
so the hub has to be reachable from the internet.

Acceptance:

- A person connects Grok Bot to their hub and asks it what is in the `winter` queue, and it answers from the hub.
- An assistant the hub has never seen connects the same way, with nothing set up for it beforehand.
- A person who declines on the approval page leaves the assistant with no access.
- A hub with sign-in turned off says that connecting an assistant needs sign-in.

### The person chooses who it is (product:choose-identity)

The approval page names the app that is asking, asks which tenant it may reach when the person belongs to several, and
lets the person choose what it acts as: an automation identity they may use, a new identity they create there, or
themselves. The assistant cannot make or change that choice.

Acceptance:

- A person creates `grok-bot` with `guest` in `winter` on the approval page and connects the assistant as it.
- A person in two tenants chooses one on the page, and the assistant reaches that one only.
- The page shows, before approval, the role and area the assistant will hold, and the site its access will be sent to.
- A contributor is not offered an identity that holds `admin`.
- Acting as the person is never selected in advance.

### The connection stays within its identity and its person (product:connection-reach)

A connected assistant reads and does only what both its identity and the person who approved it may do
(`decision:access-model/both-allow`), judged on every call. A connection belongs to one tenant and reaches nothing in
another, so overseeing two tenants takes two connections. It is offered only the tools it could use
(`product:work-tools`).

Acceptance:

- An assistant connected as a `contributor` across the tenant requeues a stalled chunk and answers a question, in any of
  the tenant's projects.
- An assistant connected as a `guest` in `winter` reads `winter`'s chunks, is offered no tool that changes one, and does
  not see `blizzard`.
- An assistant connected in one tenant is refused a call to another, even when the person who approved it belongs to
  both.
- Narrowing the identity's grant narrows the assistant from its next call, without reconnecting it.
- After a verb the approving person lacks is added to the identity, the assistant stays connected, and is refused that
  verb.
- When the person who approved it is removed from the tenant, the assistant's next call there is refused.

### Tools for keeping work moving (product:work-tools)

The first version's tools are for moving chunks along and for questions and answers (`decision:mcp-server/first-tools`).
An assistant can:

- See the queue, the backlog, and any chunk: where it is, what happened to it, and why it stopped.
- Ingest a chunk, and promote, pause, resume, requeue, restart, stop, or complete one.
- Change the order of the queue and the backlog.
- See the questions workers have asked, and answer them.

Acceptance:

- Asked what happened overnight, an assistant says which chunks landed, which are stuck, and why.
- An assistant finds a chunk that escalated, reads why, and restarts it.
- An assistant tells its person about a worker's question, and passes their answer back.
- An assistant connected as an `admin` is offered no tool that changes a graph, a cadence, or a member.

### Only a signed-in person approves a connection (product:people-approve-connections)

A connected assistant never changes its own grant. Like a key (`product:access-keys/people-create-keys`), it cannot
approve a connection or create a key, whatever its role, so ending a connection leaves nothing of it behind
(`decision:access-keys/people-create-keys`).

Acceptance:

- An assistant connected as an `admin` is refused when it tries to create a key or approve a connection.

### Connected until someone ends it (product:standing-connection)

A connection carries on without asking the person again, for as long as the person still holds the access behind it,
however long it goes unused (`decision:mcp-server/idle-connections`). The person who made it, or an admin of its tenant,
can end it.

Acceptance:

- An assistant nobody has used for six months still answers, with no new approval.
- The person sees each of their connections and when it was last used.
- Ending a connection refuses the assistant's next call and leaves the identity's other connections and keys working.
- When the person who connected it leaves the tenant, the connection ends, and the assistant's next call is refused.
- A person who is removed and later invited back finds their old connections still ended, and connects again.

### Its acts are its own on the record (product:connection-acts)

What an assistant does is recorded under its identity, the connection it came through, and the person who approved it.

Acceptance:

- A chunk an assistant ingests shows `grok-bot`, the connected app, and the person it answers to.
