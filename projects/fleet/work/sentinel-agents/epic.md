---
epic: sentinel-agents
refinement: outline
status: planned
---

# Sentinel agents

A standalone epic; its requirements are inline below.

## The problem

Every agent the fleet runs today is a worker: one of many, scaled out across runners, each working its own chunk. That
is right for building, and wrong for the upkeep a factory needs around it. Gardening routines raise proposals, and each
one waits for the operator to approve it, even the kind they approve every time. Small maintenance waits the same way,
and when a chunk escalates, nobody looks into why until the operator does. Hand those standing jobs to workers and
several of them react to the same event at once, each with a partial view, racing one another over the same proposals
and chunks. The work wants one agent, holding the role alone, the way a lock is held.

## The outcome

A tenant defines agents that each hold a single identity within a declared scope, and the factory guarantees that no two
sessions ever act in that role at the same time. Something happens, the one agent is woken, reacts, and stops. One might
tend the garden: it answers the proposals the routines raise, approving what the operator has said it may and leaving
the rest with a clear account of why. Another might keep up maintenance, or look into why a chunk escalated. A tenant
starts with none, and has only the sentinels it defines. A sentinel is not one per factory but one per scope, and within
its scope it is alone: a single activation, never two.

## What this epic is not

- A worker by another name. A sentinel agent works no chunk's graph and is never scaled out.
- An outside overseer. An assistant such as Grok Bot that watches the whole factory connects through `epic:mcp-server`;
  a sentinel is the fleet's own, and holds one role.
- A hub with a model. The hub never holds model access; the agent runs on a runner like every other session.

## Depends on

- `epic:agent-access`, for the credential and the bounded grant a sentinel acts on the hub with.

## Requirements

### Defined by the tenant (product:tenant-defined)

Each tenant configures its own sentinel agents: the role each plays, what it is told to do, and what wakes it. Beyond
the factory's own oversight, a role may be whatever the tenant wants held by one agent, such as granting every new user
a guest role. Blizzard supplies none, so a new tenant has no sentinel until someone there defines one
(`decision:sentinel-agents/none-supplied`).

Acceptance:

- A tenant defines a sentinel agent, and it runs without any change to blizzard.
- A new tenant lists no sentinel agents, and nothing runs on its behalf.

### It does what its access allows (product:acts-within-access)

A sentinel acts on the hub as an automation identity (`product:access-model/automation-identities`), and whatever that
identity's role allows it does by itself, with no further approval. What it should leave alone, though it could act, is
said in its instructions (`decision:sentinel-agents/access-decides`). It answers to the person who defined it.

Acceptance:

- A gardening sentinel whose identity holds `garden:triage` in `winter` accepts a proposal there with nobody confirming
  it.
- The same sentinel, told to leave proposals that change the public API, leaves one open for the operator and says why.
- A sentinel whose identity lacks `garden:triage` is refused when it tries to accept a proposal.

### Session settings stated inline (product:inline-settings)

A sentinel agent's definition states the settings its sessions run under, such as model tier and effort, directly.

Acceptance:

- A tenant defines a sentinel agent with its settings inline, and its sessions run under them with no worker profile
  defined anywhere.

### One per scope (product:sentinel-scope)

Each agent declares the scope it is singular within, such as one per tenant or one per project
(`decision:sentinel-agents/scopes`).

Acceptance:

- An agent declared one per project runs as exactly one agent in each project.

### Never two at once (product:exclusive-role)

The factory guarantees that no two sessions act in the same role, in the same scope, at the same time, including while a
runner is lost or a session is handed between runners. The guarantee rests on the turn: only the holder of the agent's
one granted turn may act (`product:turn-at-a-time`).

Acceptance:

- However many runners can run an agent, at most one session acts in its role at any moment.

### Every turn reaches the factory (product:every-turn-recorded)

The factory holds every turn a sentinel takes, as it happens, so what the agent did and why is always traceable. A turn
the factory never received is a turn that did not count.

Acceptance:

- For any act a sentinel made, the operator reads the turn that made it and the turns that led to it.
- A turn a runner took but never delivered changes nothing the factory acts on.

### One turn at a time (product:turn-at-a-time)

A sentinel takes one turn, the runner commits it to the hub, and only then does the hub grant the next. The agent is
never more than one turn ahead of what the factory holds, and a runner that falls silent mid-turn loses its grant rather
than holding the role (`decision:sentinel-agents/turn-timeout`).

Acceptance:

- A sentinel's next turn does not start until its previous turn is committed at the hub.
- When the runner running a sentinel goes silent, the turn it held is granted again, and the agent carries on.

### Woken, then at rest (product:wake-react-stop)

An agent is not left running. An event it is declared for wakes it, such as a gardening proposal being raised or a chunk
escalating, or so does a regular interval, such as checking that the factory is not stalled. It works through what is
queued for it, then stops. Events arriving while it sleeps or works are queued for it, not lost and not run in parallel.

Acceptance:

- A gardening routine raising a proposal wakes the gardening agent, which answers it or leaves it for the operator, and
  then stops.
- Two proposals arriving together are handled one after the other by the same agent.
- An agent declared on an interval wakes on that interval with nothing else prompting it.

### One continuing conversation (product:resumable-conversation)

Each wake resumes the agent's conversation rather than starting cold, so it remembers what it already looked into. The
conversation is the turns the factory holds, so any volunteer can resume it, not only the runner that last ran it. When
that conversation is compacted or cleared is the factory's decision, not the session's
(`decision:sentinel-agents/conversation-home`).

Acceptance:

- An agent woken a second time knows what it did on the first wake.
- An agent woken on a different runner from its last wake knows what it did there.
- The factory compacts or clears an agent's conversation according to its own policy.

### Runners volunteer (product:runner-volunteers)

A runner declares that it will run sentinel agents, and the hub hands their sessions only to runners that have
volunteered.

Acceptance:

- A runner that has not volunteered never runs a sentinel agent.
- With no volunteer available, the agent's queued wakes wait and the operator can see that they are waiting.

## Left for later

- Naming a worker profile in place of inline settings, once `epic:worker-profiles` lands. Inline settings stay equally
  legitimate.
