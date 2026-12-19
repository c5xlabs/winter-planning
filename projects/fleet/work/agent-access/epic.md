---
epic: agent-access
refinement: outline
status: planned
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

- A loosening of the builder. A worker's confinement stays exactly as it is, and an agent-operator's credential never
  reaches a builder's session.
- A way across the tenant wall. No agent acts in a tenant other than the one its work was queued in.
- A second permission model. What an agent may do is stated in the verbs, roles, and areas `epic:access-model` defines
  for people.
- A credential for an agent outside the fleet. A machine's key is `epic:access-keys`, and a connected assistant is
  `epic:mcp-server`; both outlive any one piece of work, which an agent-operator's credential never does.

## Depends on

- `epic:access-model`, for the grant an agent-operator holds and the check that holds it to it.

## Requirements

### An identity per kind of work (product:work-identity)

Work declares the kind of agent it runs as, a builder or an agent-operator, and the agent runs with that identity and no
other.

Acceptance:

- Work declared to run as an agent-operator acts on the hub through its own credential.
- Work declared to run as a builder cannot act on the hub, exactly as today.

### On behalf of a person, or as an identity (product:run-modes)

Work that acts on the hub declares how: on behalf of its person, reaching what that person reaches, or as an automation
identity (`product:access-model/automation-identities`), reaching only what both the identity's grant and its person's
allow. Either way the work answers to its person (`product:access-model/accountable-user`).

Acceptance:

- Work queued on behalf of a `blizzard` admin adds a scope to `blizzard`.
- Work running as an identity holding `contributor` in `blizzard` is refused a change to `blizzard`'s configuration,
  even when its person is an admin there, and does not see `winter`.
- An identity holding `admin` across the tenant adds a project to its tenant.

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
  that verb.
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

### Only someone who holds its reach changes it (product:edits-held-to-reach)

Changing what a standing automation does, its instructions, its graph, its schedule, or the identity it runs as, takes
the grant the automation runs with, checked against whoever makes the change at the moment they make it.

Acceptance:

- A person demoted below what their automation runs as can no longer change it. It still starts, and is refused what
  they may no longer do.

### The credential lives with the work (product:scoped-credential)

The credential an agent-operator uses is issued for its work, held only for as long as that work runs, and gone when it
ends, so an agent's authority is never a standing key someone can pick up later.

Acceptance:

- When the work ends, its credential no longer acts on the hub.

### Every act on the record (product:attributed-acts)

What an agent-operator changes is recorded as the agent's act, under the identity it ran as if any, on behalf of the
person its work answers to, so the operator can always answer who changed a setting and why.

Acceptance:

- A change an agent made shows the agent, the identity it ran as, the work it was doing, and the person it answers to.

## Left for later

- Ending work already running when its person is removed or loses a verb; for now that work finishes its step.
- Handing a departed person's automations to someone else, who would then answer for them.
