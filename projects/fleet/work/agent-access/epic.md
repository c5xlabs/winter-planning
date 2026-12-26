---
epic: agent-access
external: github:c5xlabs/winter-fleet#3064
refinement: final
status: in-progress
---

# Agents that act on the hub

A standalone epic; its requirements are inline below.

## The problem

Every agent the fleet runs has the same identity: the runner's. A runner may do runner things, claim a chunk, report on
it, hand back artifacts, and nothing else; it is not signed in to the hub as anyone, and it should not be. That
confinement is right for a builder. It leaves the work that is about the factory, rather than inside it, with no way to
be done by an agent. Gardening already works around this well: a worker submits its findings as artifacts, and a landing
node turns them into proposals. But tending the garden, watching the proposal docket, adding a scope, setting up a
repository or a cadence, or standing up a new project all need an agent that acts on the hub, and today only a person
can.

## The outcome

Work can be queued to run as a different kind of agent: not a builder, but an agent-operator, carrying a hub credential
of its own. It acts either on behalf of the person it answers to, reaching what they reach, or as a named automation
identity such as `blizzard-gardener`, reaching only that identity's role in its area (`epic:access-model`). Either way a
person stands behind it: their grants bound what it may do, and once they leave the tenant nothing of theirs starts
again. With that, the factory can set up a new project on its own, and begin to build its own products.

## What this epic is not

- A loosening of the builder. A worker's confinement stays exactly as it is, and Winter Fleet never gives a builder an
  agent-operator's credential.
- A way across the tenant wall. No agent acts in a tenant other than the one its work was queued in.
- A second permission model. What an agent may do is stated in the verbs, roles, and areas `epic:access-model` defines
  for people.
- A credential for an agent outside the fleet. A machine's key is `epic:access-keys`, and a connected assistant is
  `epic:mcp-server`; both outlive any one piece of work, which an agent-operator's credential never does.
- A judgment of the machine. Every runner in the tenant is trusted (`product:runners-trusted`). Runners that need not be
  are `epic:untrusted-runners`.

## Depends on

- `epic:access-model`, for the grant an agent-operator holds and the check that holds it to it.
- `epic:access-keys`, for the rule that only a signed-in person creates a key, and for narrowing the events to one key.

## Requirements

### An identity per kind of work (product:work-identity)

A graph marks which of its steps act on the hub. Those run as an agent-operator, with the access chosen for the work
(`product:run-as-chosen`), and every other step runs as a builder. In a session the fleet runs, Winter Fleet's CLI uses
only the credential issued to that step, and none in a builder's. It never uses a sign-in or an access key stored on the
machine, so work never acts as whoever owns the machine it landed on. One gap is accepted, in a subagent's first second
on OpenCode 2 (`decision:agent-access/subagent-window`).

Acceptance:

- A graph builds a change and then sets up a cadence. Only the step marked as acting on the hub is given access to it.
- A step that is not marked is given no access to the hub, whatever the work was set to run as.
- An admin is signed in on the machine their runner is on. A builder's attempt there to requeue a chunk with Winter
  Fleet's CLI is refused, and an agent-operator's acts are its own, never the admin's.

### On behalf of a person, or as an identity (product:run-modes)

Work that acts on the hub declares how: on behalf of its person, reaching what that person reaches, or as an automation
identity (`product:access-model/automation-identities`), reaching only what both the identity's grant and its person's
allow. Either way the work answers to its person (`product:access-model/accountable-user`), who is whoever promoted it
once it has been promoted.

Acceptance:

- Work queued on behalf of a `blizzard` admin adds a scope to `blizzard`.
- A contributor queues work on their own behalf and an admin promotes it. It reaches what the admin reaches.
- Work running as an identity holding `contributor` in `blizzard` is refused a change to `blizzard`'s configuration,
  even when its person is an admin there, and does not see `winter`.
- An identity holding `admin` across the tenant adds a project to its tenant.

### What work runs as is chosen and shown (product:run-as-chosen)

Whoever queues work or sets up a cadence chooses what it runs as, on the board or from the CLI: a builder, an
agent-operator on their own behalf, or an agent-operator as an automation identity. The choice covers the steps its
graph marks as acting on the hub. Left alone, every step is a builder, which is what every agent is today: it does its
chunk's work and has no access to the hub beyond that. Access is therefore something a person gives to work, never
something work has because nobody chose.

Acceptance:

- Work queued without a choice runs as a builder, exactly as it would have before this epic.
- The choices offer only the identities the person may use, and none at all to someone who may use none.
- An admin sets a cadence to run as `blizzard-gardener`, and its next chunk does.
- A chunk's detail and a cadence's detail show what it runs as, on the board and in the CLI.
- A person who holds the access it takes changes what a cadence runs as from its detail, and the next chunk it mints
  runs that way. Anyone else sees the choice and cannot change it.

### Never above the person it answers to (product:bounded-by-queuer)

An agent-operator's authority is borrowed from its person and can never exceed theirs: work does only what both its
identity and its person may do (`decision:access-model/both-allow`), and starts only while that person belongs to the
tenant. A change to what either may do never stops the work from starting. Work an agent-operator queues answers to the
same person and reaches no further than the agent itself (`decision:agent-access/queuer-leaves`).

Acceptance:

- A tenant admin queues work as an identity holding `admin` across the tenant, and it runs.
- A contributor's attempt to queue work as an identity holding `admin` anywhere is refused.
- A person who is `admin` of `blizzard` and a guest elsewhere may queue work as a `blizzard` admin identity, and is
  refused a tenant-wide one.
- After a verb its person lacks is added to an identity, work already set to run as it keeps starting, and is refused
  that verb. Once the person is granted it, the act succeeds from the work's next start.
- Narrowing an identity's grant narrows every piece of work that runs as it from its next start.
- When a person loses a verb their automation uses, the automation still starts, and is refused that act with the verb
  it needed named.
- Work an agent-operator queues shows the same person as the agent's own work, and is refused any grant the agent lacks.

### An agent may hold any verb (product:no-reserved-acts)

An agent may hold any verb a person may, managing members and their roles included, and may act as a hub administrator,
creating tenants among the rest, when it works on behalf of a person who is one
(`decision:agent-access/no-reserved-acts`). It never does more than the person it answers to, and never changes its own
grant. Only creating access keys and approving connections wait for a signed-in person, as they do for everything that
is not one (`decision:access-keys/people-create-keys`).

Acceptance:

- Work running as an identity that holds `user:manage` makes a member a contributor, and the record shows the agent and
  the person it answers to.
- Work on behalf of a hub administrator creates a tenant. The same work on behalf of anyone else is refused.
- An agent's attempt to widen its own identity's grant, or to create an access key, is refused.

### Every runner is trusted (product:runners-trusted)

Any runner in the tenant may be handed an agent-operator's work, and with it the privileged access that work runs with,
whoever set the runner up or owns the machine it is on, and even when that person holds none of that access themselves.
Whoever controls the machine could use that access while the work runs, and so could another agent working there at the
same time. This is an accepted risk (`decision:agent-access/runners-trusted`), so an operator adds only machines they
trust, and Winter Fleet says so where a runner is added.

Acceptance:

- An admin's work runs with the admin's access on a runner that a contributor owns the machine of.
- The same work reaches the same things on every runner that takes it.
- Someone adding a runner is told, on the board and in the CLI, that its machine will be trusted with the access of any
  work it runs.

### Only someone who holds its reach changes it (product:edits-held-to-reach)

Changing what a standing automation does, its instructions, its graph, its schedule, or the identity it runs as, takes
the grant the automation runs with, checked against whoever makes the change at the moment they make it. The same holds
for a promoted chunk with steps that act on the hub: sending it to another step or graph, leaving its agents a note,
grouping work into it, or changing what it runs as takes the grant it runs with. A combined chunk keeps the choice of
the one it was grouped into.

Acceptance:

- A person demoted below what their automation runs as can no longer change it. It still starts, and is refused what
  they may no longer do.
- An admin promotes a chunk that acts on the hub on their behalf. A contributor may pause it, and is refused when they
  restart it at another step or leave it a note.

### The credential lives with the work (product:scoped-credential)

The credential an agent-operator uses is issued for one step of its work, held only for as long as that step runs, and
gone when it ends, so an agent's authority is never a standing key someone can pick up later.

Acceptance:

- When the step ends, its credential no longer acts on the hub.

### Every act on the record (product:attributed-acts)

What an agent-operator changes is recorded as the agent's act, under the identity it ran as if any, on behalf of the
person its work answers to, so the operator can always answer who changed a setting and why. The board's events can be
narrowed to what agents did, and to one automation identity, access key, assistant, or sentinel as each arrives, so a
night's acts read in one place.

Acceptance:

- A change an agent made shows the agent, the identity it ran as, the work it was doing, and the person it answers to.
- An operator filters the events to `blizzard-gardener` and sees everything it changed last night, in order.
- An operator sees only what agents did, with nothing people did by hand, on the board or from the CLI.
- A member granted only `winter` sees only what agents did in `winter`.

## Left for later

- Ending work already running when its person is removed or loses a verb; for now that work finishes its step.
