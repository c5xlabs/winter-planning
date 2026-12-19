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
sessions ever act in that role at the same time. Something happens, the one agent is woken, reacts, and stops. Each wake
is a new conversation that opens with the notes the last one left, so a sentinel remembers what matters without paying
to read everything it ever said. One might tend the garden: it answers the proposals the routines raise, approving what
the operator has said it may and leaving the rest with a clear account of why. Another might keep up maintenance, or
look into why a chunk escalated. A tenant starts with none, and has only the sentinels it defines. A sentinel is not one
per factory but one per scope, and within its scope it is alone: a single activation, never two.

## What this epic is not

- A worker by another name. A sentinel agent works no chunk's graph and is never scaled out.
- An outside overseer. An assistant such as Grok Bot that watches the whole factory connects through `epic:mcp-server`;
  a sentinel is the fleet's own, and holds one role.
- A builder. A sentinel has no workspace and no code, and turns what it finds into work for the fleet to do.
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

### No workspace and no code (product:no-workspace)

A sentinel runs with no workspace: no environment, no worktree, and no copy of any repository. It knows what the hub
shows it, such as chunks, conversations, findings and proposals, and it acts through the hub. Work that needs the code
is work it creates for the fleet (`decision:sentinel-agents/no-workspace`).

Acceptance:

- A sentinel runs on a runner that has no workspace configured, and takes no environment from the chunks on one that
  has.
- A sentinel woken by an escalated chunk reads the chunk's conversations and artifacts in the hub, and creates a chunk
  for the fix it thinks is needed.

### Session settings stated inline (product:inline-settings)

A sentinel agent's definition states the settings its sessions run under directly, and they are the ones a graph gives
its sessions: the models it may use, effort, rotation, compaction, and the coding harnesses it accepts. A setting means
the same in both places, and one added for graphs is there for sentinels too.

Acceptance:

- A tenant defines a sentinel agent with its settings inline, and its sessions run under them with no worker profile
  defined anywhere.
- Settings copied from a graph's session into a sentinel's definition are accepted unchanged and have the same effect.

### Defined in a file (product:definition-file)

A sentinel's whole definition can be written as a YAML file, in the manner of a graph, with its instructions inline or
in a file beside it. Giving the hub the file defines the sentinel, or updates the one of that name. The board's form and
the file edit the same definition, so either can be used on a sentinel made with the other. A changed definition takes
effect with the sentinel's next conversation, and its notes and queue carry over.

Acceptance:

- An operator defines a sentinel from a file, opens it in the board's form, and finds every setting there.
- A sentinel made on the board is read back as a file, and giving that file to the hub again changes nothing.
- A file with a mistake is refused whole, naming the mistake, and the sentinel stays as it was.
- An operator edits a definition as a file on the board, without leaving the page.
- Changing a sentinel's instructions while it is working leaves that conversation on the old ones.

### A lifetime scope of tenant or project (product:sentinel-scope)

Each sentinel is defined with a **lifetime scope**, `tenant` or `project`, which says where only one conversation of it
may run at a time (`decision:sentinel-agents/scopes`). A tenant sentinel has at most one running across the whole
tenant. A project sentinel has at most one for each project, with its own notes and its own queue of wakes, and the
conversations of different projects may run side by side. The lifetime scope says nothing about what the agent may
reach: that is its access alone (`product:acts-within-access`), so a project sentinel acts in any project its identity
allows.

Acceptance:

- A tenant sentinel woken by events in `winter` and in `blizzard` handles both one after the other, and its notes cover
  both.
- A project sentinel woken in `winter` and in `blizzard` runs as two conversations, which may run at the same time, and
  neither knows what the other did.
- Two events in `winter` never run two conversations of the same project sentinel for `winter` at once.
- A project sentinel woken in `winter`, whose identity reaches the whole tenant, changes something in `blizzard`.

### Never two at once (product:exclusive-role)

The factory guarantees that no two conversations of one sentinel run in the same lifetime scope at the same time,
including while a runner is lost. Whoever runs a sentinel holds it for as long as they keep in touch with the hub, and
once they lose it, nothing more they send is accepted.

Acceptance:

- However many runners can run an agent, at most one conversation of it runs in its scope at any moment.
- A runner that lost a sentinel and comes back is refused when its agent tries to act on the hub.

### Every turn reaches the factory (product:every-turn-recorded)

The factory holds every turn a sentinel takes, as it happens, so what the agent did and why is always traceable. A turn
the factory never received is a turn that did not count.

Acceptance:

- For any act a sentinel made, the operator reads the turn that made it and the turns that led to it.
- A turn a runner took but never delivered changes nothing the factory acts on.

### One turn at a time (product:turn-at-a-time)

A sentinel takes one turn, the runner saves it to the hub, and only then does the next begin, so the agent is never more
than one turn ahead of what the factory holds. A runner that falls silent, or a turn that never ends, loses the sentinel
rather than holding it (`decision:sentinel-agents/turn-timeout`), and another runner takes it up in a new conversation,
with the last saved notes and whatever was not finished.

Acceptance:

- A sentinel's next turn does not start until its previous turn is saved at the hub.
- When the runner running a sentinel goes silent, another takes the sentinel up, and the event it was working on is
  handled again.
- A turn that arrives after its runner lost the sentinel can be read, marked as late, and is not built on.

### Woken, then at rest (product:wake-react-stop)

An agent is not left running. An event it is declared for wakes it, such as a gardening proposal being raised or a chunk
escalating, or so does a regular interval, such as checking that the factory is not stalled. It works through what is
queued for it, then stops. Events arriving while it sleeps or works are queued for it, not lost and not run in parallel.

Acceptance:

- A gardening routine raising a proposal wakes the gardening agent, which answers it or leaves it for the operator, and
  then stops.
- Two proposals arriving together are handled one after the other by the same agent.
- An agent declared on an interval wakes on that interval with nothing else prompting it.

### Notes carried from wake to wake (product:notes-between-wakes)

Each wake is a new conversation, opening with the sentinel's instructions, its notes, and what woke it
(`decision:sentinel-agents/fresh-each-wake`). Before it stops it updates the notes with what the next wake should know:
what it left for the operator and why, and what it is still watching. The notes have a limit on their size, so a wake
costs about the same however long the sentinel has served. Its earlier conversations stay in the hub, and it can look
one up when the notes are not enough.

Acceptance:

- A sentinel that left a proposal for the operator on one wake knows on the next that it did, and why.
- A sentinel woken on a different runner from its last wake opens with the same notes.
- A sentinel's hundredth wake opens with no more than its instructions, its notes, and the event.
- A sentinel asked about something its notes leave out finds it in an earlier conversation.

### A long conversation is kept in bounds (product:bounded-conversation)

Events can arrive faster than a sentinel finishes them, so one conversation might run for days. A sentinel's definition
takes the same two settings a graph's sessions do. **Rotation** ends a conversation that has grown past a limit, such as
250,000 tokens or a number of turns: the sentinel finishes the event in hand, updates its notes, and goes on with its
queue in a new conversation. **Compaction** covers a single event that outgrows the conversation by itself, summarizing
it in place so the work can finish. Both have defaults, so no sentinel is left without bounds.

Acceptance:

- A sentinel fed an event every five minutes for four days rotates each time it passes its limit, misses no event, and
  never runs two conversations at once.
- A rotation happens between events, never partway through one.
- An event that passes the compaction setting by itself is compacted and carried through to its end.
- A sentinel defined without either setting rotates and compacts at the defaults.
- A sentinel rotates at 250,000 tokens unless its definition says otherwise.
- An operator sees in a sentinel's history where it rotated or compacted.

### Runners volunteer (product:runner-volunteers)

A runner's configuration says which sentinels it serves, beside the projects it serves for chunks: the tenant's, those
of one project or several, those of all projects, or none. Serving the tenant takes up sentinels whose lifetime scope is
`tenant`, and serving a project takes up that project's conversations of sentinels whose lifetime scope is `project`.
All projects includes one created later. The hub hands a conversation only to a runner that serves it, and whose coding
harnesses its definition accepts.

Acceptance:

- A runner whose configuration names no sentinels never runs one.
- A runner serving sentinels in `winter` runs a project sentinel woken in `winter`, never the same one woken in
  `blizzard`, and never a tenant sentinel.
- A runner serving all projects takes up sentinels in a project created afterwards, with no change to its configuration.
- A runner serves sentinels in a project whose chunks it does not serve.
- With no runner serving it, a sentinel's queued wakes wait and the operator can see that they are waiting.

### A runner keeps to its limits (product:runner-limits)

Everything that holds a runner back from starting work holds it back from sentinels too: a subscription with nothing
left, its pace, its budget, its schedule, and being paused. The runner checks before it takes up a sentinel and again
before each event in the queue. Held back partway through a queue, it finishes the event in hand, saves the notes, and
gives the sentinel up, so another runner can carry on. What a sentinel spends counts as the runner's spending.

Each entry that says which sentinels a runner serves also says whether they count toward the number of agents it may run
at once. Unless the entry says so, they do not (`decision:sentinel-agents/agent-count`).

Acceptance:

- A runner whose subscription has nothing left takes up no sentinel, and another runner serving it does.
- A runner that goes over its pace while a sentinel has three events queued finishes the one in hand, and another runner
  handles the rest.
- A subscription that runs out partway through an event gives the sentinel up, and the event is handled again.
- A runner limited to two agents, whose sentinels count, takes up no sentinel while it works two chunks, and takes only
  one chunk while it runs a sentinel.
- The same runner, whose sentinels do not count, runs a sentinel beside its two chunks.
- A sentinel that waits because every runner serving it is held back says so on its page, and says what holds them.

### Sentinels are managed on the board and from the CLI (product:manage-sentinels)

The board has a page for the tenant's sentinels, showing for each what it is doing now, asleep, working, or waiting for
a runner, when it last woke and why, and how many wakes are queued. A project sentinel shows this for each project it
has been woken in. An operator defines one there: its name, its instructions, what wakes it, its lifetime scope, the
identity it acts as, and its session settings, through a form or as a file (`product:definition-file`). Opening one
shows its notes and its conversations, the running one and those before it, turn by turn, with what woke each and what
it changed. An operator can correct the notes. Whatever the board lets an operator do with a sentinel, the CLI does too.
A runner's own page shows which sentinels it serves, the one it is running, turn by turn, and those it ran before.

Acceptance:

- An operator defines a sentinel on the board, and edits and removes it there.
- An operator pauses a sentinel. Its wakes queue while it is paused, and it works through them once resumed.
- An operator wakes a sentinel by hand to see what it does, and the wake joins its queue like any other.
- From something a sentinel changed, an operator reaches the turn that changed it.
- An operator corrects a sentinel's notes, and its next conversation opens with the correction.
- The choices of identity are only those the person defining it may use.
- A sentinel with no runner to run on says so on its page.
- On a runner, an operator sees which sentinels it serves and follows the one it is running.
- Each of these can be done from the CLI.

## Left for later

- Naming a worker profile in place of inline settings, once `epic:worker-profiles` lands. Inline settings stay equally
  legitimate.
