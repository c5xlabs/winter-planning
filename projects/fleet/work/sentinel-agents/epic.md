---
epic: sentinel-agents
external: github:c5xlabs/winter-fleet#3065
refinement: final
status: in-progress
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
- A general-purpose agent. It has the Winter Fleet CLI and the web, and no other tool.
- A hub with a model. The hub never holds model access; the agent runs on a runner like every other session.

## Depends on

- `epic:access-model`, for the identity a sentinel acts as, the person it answers to, the check that they still belong,
  and the record of its acts. It does not wait for the whole epic (`decision:epics-build-on-parts`).
- `epic:agent-access`, for the CLI that uses only the credential a session was given, and later for narrowing the events
  to what a sentinel did.

## Requirements

### Defined by the tenant (product:tenant-defined)

Each tenant configures its own sentinel agents: the role each plays, what it is told to do, and what wakes it. Beyond
the factory's own oversight, a role may be whatever the tenant wants held by one agent, such as deciding which waiting
chunks are worth promoting. Winter Fleet supplies none, so a new tenant has no sentinel until someone there defines one
(`decision:sentinel-agents/none-supplied`).

Acceptance:

- A tenant defines a sentinel agent, and it runs without any change to Winter Fleet.
- A new tenant lists no sentinel agents, and nothing runs on its behalf.

### It does what its access allows (product:acts-within-access)

A sentinel acts on the hub as an automation identity (`product:access-model/automation-identities`), and whatever that
identity's role allows it does by itself, with no further approval. What it should leave alone, though it could act, is
said in its instructions (`decision:sentinel-agents/access-decides`). It answers to the person who defined it.

Acceptance:

- A gardening sentinel whose identity holds `garden:triage` in `winter` accepts a proposal there with nobody confirming
  it.
- The same sentinel, told to leave proposals that change the public API, leaves one open for the operator and reports
  why (`product:operator-reports`).
- A sentinel whose identity lacks `garden:triage` is refused when it tries to accept a proposal.
- The chunk made from a proposal a sentinel accepted shows the person the sentinel answers to.

### No workspace and no code (product:no-workspace)

A sentinel runs with no workspace: no environment, no worktree, and no copy of any repository. It knows what the hub
shows it, such as chunks, conversations, findings and proposals, and it acts through the hub. Work that needs the code
is work it creates for the fleet (`decision:sentinel-agents/no-workspace`).

Acceptance:

- A sentinel runs on a runner that has no workspace configured, and takes no environment from the chunks on one that
  has.
- A sentinel woken by an escalated chunk reads the chunk's conversations and artifacts in the hub, and creates a chunk
  for the fix it thinks is needed.

### Only the Winter Fleet CLI and the web (product:sentinel-tools)

A sentinel has two tools: the Winter Fleet CLI, through which it reads and acts on the hub, and web lookup, searching
and reading pages. It cannot run any other command, or read or write a file on the machine it runs on, whatever the
runner lets its workers do (`decision:sentinel-agents/tools`).

Acceptance:

- A sentinel looks up a library's release notes on the web, and creates a chunk that cites them.
- A sentinel told to read a file on the runner's machine, or to run a command other than the Winter Fleet CLI's, is
  refused. So is one told to have the Winter Fleet CLI read the file for it.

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
once they lose it, nothing more they try to do on the hub is accepted. A runner that falls silent loses the sentinel
rather than holding it (`decision:sentinel-agents/turn-timeout`), and another takes it up in a new conversation, with
the last saved notes and the events still queued.

Acceptance:

- However many runners can run an agent, at most one conversation of it runs in its scope at any moment.
- A runner that lost a sentinel and comes back is refused when its agent tries to act on the hub.
- When the runner running a sentinel goes silent, another takes the sentinel up and goes on with the next event in its
  queue.

### Every turn reaches the factory (product:every-turn-recorded)

A sentinel's conversation is saved to the hub as it happens, so an operator can follow it live and read afterwards what
it did and why. If its runner is lost, the last moments may not have been saved, and the conversation says that it was
cut short. What a sentinel does on the hub takes effect when it does it, and stands whatever becomes of its
conversation.

Acceptance:

- For an act a sentinel made, the operator reads the conversation that led to it.
- An operator watches a sentinel's turns appear while it works.
- A sentinel accepts a proposal and its runner is lost a moment later. The proposal stays accepted.

### Each event a sentinel handles is a trace (product:sentinel-traces)

A chunk's steps already reach the operator's observability backend as traces (`initiative:tracing`). A sentinel works no
chunk, so each event it handles becomes a trace of its own, sent to the same place and only where tracing is turned on.
It shows how long the event waited, each time the model was run, the commands the sentinel used, what it spent, and how
the event ended. Like a chunk's, it never carries what was said: no instructions, notes, reports, or conversation.

Acceptance:

- An operator asks their backend why a proposal took an hour to be answered, and sees that it waited fifty minutes
  behind other events and was worked on for ten.
- One conversation handles three events, and the operator sees three traces, each with its own commands and cost.
- From the trace of an event about an escalated chunk, the operator reaches the trace of the step that escalated.
- An event cut short by its time limit or a lost runner still has a trace, and the trace says which it was.
- An operator compares what each sentinel spent last week in the same backend they use for chunks.

### Woken, then at rest (product:wake-react-stop)

An agent is not left running. What it is declared for wakes it: any of the events below, a regular interval, such as
checking hourly that the factory is not stalled, or an operator waking it by hand. It works through what is queued for
it, then stops. Events arriving while it sleeps or works are queued for it, not lost and not run in parallel. At most
one interval wake waits at a time.

| Event                  | When it happens                                                   |
| ---------------------- | ----------------------------------------------------------------- |
| Proposal raised        | A gardening proposal is waiting for an answer.                    |
| Chunk awaits promotion | A chunk is put forward, and nothing has released it to the fleet. |
| Chunk escalated        | A chunk has stopped and needs someone to look at it.              |
| Question asked         | A worker asked a question and is waiting for the answer.          |
| Gate opened            | A chunk is waiting at a gate for a decision.                      |
| Chunk delivered        | A chunk's work has landed.                                        |

Acceptance:

- A gardening routine raising a proposal wakes the gardening agent, which answers it or leaves it for the operator, and
  then stops.
- Two proposals arriving together are handled one after the other by the same agent.
- An agent declared on an interval wakes on that interval with nothing else prompting it.
- An hourly sentinel paused for a week checks once when it is resumed, not once for each hour it missed.
- A worker asks a question, and a sentinel declared for questions, whose identity holds `question:answer`, answers it
  and the worker goes on.

### Each event is handed over once, with a time limit (product:event-time-limit)

An event is processed once a sentinel has started on it, and is never handed over again, however that conversation ends.
If the sentinel cannot start at all, because a sign-in has expired or a model is refused, the event stays in the queue
and the sentinel says what is wrong. A sentinel has thirty minutes for each event, or whatever its definition says
instead. When the time runs out its conversation is stopped, and it goes on with the next event in a new one, so a
sentinel that goes astray never holds up the rest (`decision:sentinel-agents/handed-over-once`).

Acceptance:

- A sentinel still working on an event after thirty minutes is stopped, and starts on the next one.
- What it did for that event before it was stopped stands.
- A runner's sign-in to its model has expired while five events are queued. All five are still queued once it is
  renewed.
- The person a sentinel answers to is removed while it works through its queue. It finishes the event in hand and starts
  on no other (`product:access-model/checked-at-start`).
- The sentinel's history shows which conversations were cut short, by the time limit or by a lost runner, and on which
  event. An operator can wake the sentinel by hand to look at it again.

### A spending limit, as a chunk has (product:sentinel-spend-limit)

A sentinel's definition can set a limit in dollars on what it spends in a day, counted the way a chunk's limit counts.
When it reaches the limit it finishes the event in hand and is paused, saying why, until an operator resumes it. As with
a chunk, there is no limit unless one is set.

Acceptance:

- A sentinel limited to ten dollars a day reaches it, finishes its event, and shows as paused by its limit with what it
  spent. Its events go on queuing.
- The limit counts what the sentinel spent on every runner that ran it.
- A sentinel's page shows what it spent over the last day, whether or not it has a limit.

### Notes carried from wake to wake (product:notes-between-wakes)

Each wake is a new conversation, opening with the sentinel's instructions, its notes, and what woke it
(`decision:sentinel-agents/fresh-each-wake`). After each event it updates the notes with what its next conversation
should know: what it left for the operator and why, and what it is still watching. The notes have a limit on their size,
so a wake costs about the same however long the sentinel has served. Its earlier conversations stay in the hub, and it
can look one up when the notes are not enough.

Acceptance:

- A sentinel that left a proposal for the operator on one wake knows on the next that it did, and why.
- A sentinel woken on a different runner from its last wake opens with the same notes.
- A sentinel cut short on its sixth event opens next time with what it noted after the fifth.
- A sentinel's hundredth wake opens with no more than its instructions, its notes, and the event.
- A sentinel asked about something its notes leave out finds it in an earlier conversation.

### A long conversation is kept in bounds (product:bounded-conversation)

Events can arrive faster than a sentinel finishes them, so one conversation might run for days. A sentinel's definition
takes the same two settings a graph's sessions do. **Rotation** ends a conversation that has grown past a limit, such as
250,000 tokens: the sentinel finishes the event in hand, updates its notes, and goes on with its queue in a new
conversation. **Compaction** covers a single event that outgrows the conversation by itself, summarizing it in place so
the work can finish. Both have defaults, so no sentinel is left without bounds.

Acceptance:

- A sentinel fed an event every five minutes for four days rotates each time it passes its limit, misses no event, and
  never runs two conversations at once.
- A rotation happens between events, never partway through one.
- An event that passes the compaction setting by itself is compacted and carried through to its end.
- A sentinel defined without either setting rotates and compacts at the defaults.
- A sentinel rotates at 250,000 tokens unless its definition says otherwise.
- An operator sees in a sentinel's history where it rotated or compacted.

### Reports for the operator (product:operator-reports)

A sentinel can send the operator a report, a deliberate act of its own like accepting a proposal: a summary of what it
did, the reason it left something alone, or an answer it was asked for. Its instructions say when it should. A report is
written for people, where its notes are written for its next wake (`decision:sentinel-agents/reports-apart`).

The board shows the reports of every sentinel in one feed, newest first, and each says which sentinel wrote it, when,
and what it is about. A report about a chunk or a proposal shows there too ([mockup](./mockups/hub-reports.html)).

Acceptance:

- A gardening sentinel leaves a proposal open and reports why. The operator reads the reason in the feed, and on the
  proposal itself.
- A sentinel told to sum up each morning sends one report a day, and nothing else it does appears in the feed.
- From a report, the operator reaches the conversation it came from.
- An operator narrows the feed to one sentinel or one project, and reads the same feed from the CLI.
- A member granted only `winter` sees no report about `blizzard`.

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
- A subscription that runs out partway through an event gives the sentinel up, and another runner handles the next one.
- A runner limited to two agents, whose sentinels count, takes up no sentinel while it works two chunks, and takes only
  one chunk while it runs a sentinel.
- The same runner, whose sentinels do not count, runs a sentinel beside its two chunks.
- A sentinel that waits because every runner serving it is held back says so on its page, and says what holds them.

### Who may manage and read a sentinel (product:sentinel-verb)

This epic adds one verb to those of `product:access-model/verbs`, `sentinel:edit`, held tenant-wide and given to
`admin`: define, change, pause, wake, or remove a sentinel, and correct its notes. Seeing a sentinel takes `fleet:view`,
and reading its notes and conversations takes `transcript:read`, each held everywhere the sentinel's identity reaches,
since it may speak of anything it can see.

Acceptance:

- A contributor sees a sentinel and reads its conversations, and is refused when they try to pause it.
- A member granted only `winter` does not see a sentinel whose identity reaches the whole tenant.
- A member granted only `winter` reads the conversations of a sentinel whose identity reaches only `winter`.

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
- The hub's tools from `epic:mcp-server` in place of the CLI, so that a sentinel needs no shell at all.
