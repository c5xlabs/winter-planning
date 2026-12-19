# Access by verb, per area decisions

## Reach is verbs, bundled into roles, held per area (decision:access-model/verbs-per-area)

**Decider:** product owner

What a person or an agent may do is a set of verbs, bundled into named roles and held in an area, the tenant or one
project. One shape serves members whose reach differs by project and agents whose reach must be exactly what their work
needs, so `epic:agent-identity` grants an agent in these terms rather than inventing its own.

## A project is an area (decision:access-model/project-areas)

**Decider:** product owner

A project bounds what a person can see and change, so someone without a grant covering it does not reach it at all. This
reverses `initiative:projects`, which made a project a lens over the tenant that anyone in it could look through. A
tenant holding many projects worked by different people needs the boundary more than it needs the one shared view.

## Work always answers to a person (decision:access-model/accountable-user)

**Decider:** product owner

Every chunk and automation is accountable to one person, propagated unchanged to everything it starts, and never to an
area or an identity. An agent runs the work, so someone must be accountable for what it does: an automation owned by an
area would keep running after the person who set it up left, and nobody would answer for it.

## Eligibility is checked when work starts (decision:access-model/checked-at-start)

**Decider:** product owner

Removing or demoting a person stops their work from starting, and leaves what is already running to finish its step. It
is the least a first version can do and still let an operator cut off a departed employee's work; ending running work
and handing a departed person's automations to someone else can come later.

## Who answers for a chunk (decision:access-model/ingested-work)

**Decider:** product owner

A chunk answers to whoever ingested it until it is promoted, and then to whoever promoted it. Ingesting is putting work
forward and promoting is signing off on it, so the person who released it to the fleet answers for what it does; a chunk
a cadence promotes answers to the cadence's person.

## The verbs (decision:access-model/verb-set)

**Decider:** product owner

**Open.** Which verbs exist and how finely they cut: one verb for every change to a project's configuration, or separate
verbs for its cadences, its garden, its links, and its routines. A finer set lets an agent be granted less, but every
added verb is one more thing an operator must understand to read a grant. It blocks `product:verbs` and `product:roles`.

## Roles a tenant defines (decision:access-model/custom-roles)

**Decider:** product owner

**Open.** Whether a tenant may define roles of its own from the verbs, or holds only the roles blizzard ships, with
built-in roles added where a common need shows up. An outside agent that should put work forward and do nothing else
fits none of the three roles. It blocks `product:roles`.

## What a project-only member sees of the tenant's records (decision:access-model/shared-record-visibility)

**Decider:** product owner

**Open.** Whether a member granted only some projects sees the work sources and repositories those projects link, every
one the tenant holds, or none; and whether they see the tenant's graphs, which every project shares. It blocks
`product:tenant-records`.

## Promoting as a verb of its own (decision:access-model/promote-verb)

**Decider:** product owner

**Open.** Whether promoting a chunk becomes its own verb, held by admins, so a contributor can put work forward and only
an admin can release it. Contributors promote today, as part of controlling a chunk, so splitting it out takes something
from them, the one exception to `product:carry-over`. The split also lets an outside agent such as Grok Bot suggest work
without being able to release it, which no role it could hold today allows. It blocks `product:verbs` and
`product:roles`.
