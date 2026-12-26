# Access by verb, per area decisions

## New commands go to the Rust client (decision:access-model/new-commands)

**Decider:** product owner

The commands this epic adds go to `winter hub` alone. The Python client leaves in 0.9, so a second copy would be written
to be deleted.

## People on a runner's pages are checked again behind the page (decision:access-model/runner-session)

**Decider:** product owner

This is about the people who open a runner's pages, not about the runner's own credential. Their session keeps its
length, 8 hours unless the host sets another. While it lasts, the runner checks the person with the hub again, so a lost
grant is felt within 15 minutes. It asks behind the open page, since sending the browser back to sign in would reload
the page and lose an unsaved edit.

While the hub cannot be reached, a session keeps working for up to an hour after the last check, since a runner's pages
are most needed when the hub is down. A lost grant can then take that hour to be felt. A session from before the upgrade
is not checked, and runs to its expiry.

## Work moves ahead only of its own project's (decision:access-model/top-of-list)

**Decider:** product owner

Someone who controls work in one project places a promoted or demoted chunk only among the places that project's work
already holds, whether they ask for the top or for the place after another chunk. Otherwise promoting would pass work
they cannot see, which moving a chunk within the queue forbids.

## An invitation adds, and never lowers (decision:access-model/invite-a-member)

**Decider:** product owner

Someone who is already a member and accepts an invitation into a project gains the role it names there. It never takes
away what they hold. Spending the invitation for nothing, as today, would leave the person without the work they were
invited to.

## Work waits when an outsider removes its person (decision:access-model/outside-handover)

**Decider:** product owner

A hub administrator who is no member of the tenant may remove a member, as today, and does not choose who takes over.
The work waits for an admin of the tenant, who knows whose it should be.

## What a project-only member may still infer (decision:access-model/inferred-facts)

**Decider:** product owner

Four things may tell a member granted one project that another exists, though never its name: gaps in ids that count
upward, a refusal that a slug is taken, a refusal that an issue is already held by "a chunk in another project", and a
chunk that stands first in its own line to land yet waits. Hiding them would mean renumbering released ids or accepting
work twice.

## An identity reaches only as far as its person too (decision:access-model/both-allow)

**Decider:** product owner

Whatever acts as an automation identity, a cadence, a key, or a connected assistant, does only what both the identity
and the person it answers to may do. Several people's work can run as one identity, and requiring each of them to hold
all of it would let one person's addition stop everyone else's work. Letting the addition through would be worse,
because work would gain a reach the person answering for it does not have. A person's loss narrows their work the same
way, without stopping it (`decision:access-model/checked-at-start`).

## Managing members takes a tenant-wide grant (decision:access-model/members-tenant-wide)

**Decider:** product owner

Someone who is an admin of every project, and holds no tenant-wide role, grants roles inside those projects and does not
manage the tenant's members. Otherwise gathering enough projects would quietly add up to control of the tenant.

## A fixed list of nineteen verbs (decision:access-model/verb-set)

**Decider:** product owner

The verbs are the ones Winter Fleet checks today, with the three that covered too much divided. Triaging the garden
leaves `chunk:control`, routines and cadences leave `graph:edit`, and a project's settings and its links leave
`config:edit`, so an agent can be trusted with one project's garden without also holding its work or its cadences.
Creating a work item joins `chunk:ingest`, because it puts work forward and releases nothing. Seeing the backlog takes
`fleet:view`, as seeing the queue does: an agent that watches what is waiting should not need the power to reorder it.
Verbs stay fixed because each one names acts Winter Fleet itself checks.

## A tenant defines its own roles (decision:access-model/custom-roles)

**Decider:** product owner

Roles are a tenant's own records, seeded with `guest`, `contributor`, and `admin`, and not a set Winter Fleet ships and
extends. Agents need reaches as varied as their work, and waiting for Winter Fleet to add a role for each would push
operators to grant too much. `admin` alone is fixed, so no edit can leave a tenant with nobody able to manage it.

## What a project-only member sees of the tenant's records (decision:access-model/shared-record-visibility)

**Decider:** product owner

A member granted only some projects sees the work sources and repositories those projects link, and all the tenant's
graphs, since every project shares them. Forges, credentials, secret names, hosts, and runners show only to someone with
a tenant-wide grant: they belong to the tenant, and nobody needs them to work in a project.

## Promoting stays part of controlling work (decision:access-model/promote-verb)

**Decider:** product owner

Promoting a chunk stays within `chunk:control`, not a verb of its own, so contributors keep what they can do today.
Someone who should only suggest work, a person or an outside agent such as Grok Bot, is granted `chunk:ingest` without
`chunk:control`, which already keeps them from releasing it.

## Reach is verbs, bundled into roles, held per area (decision:access-model/verbs-per-area)

**Decider:** product owner

What a person or an agent may do is a set of verbs, bundled into named roles and held in an area, the tenant or one
project. One shape serves members whose reach differs by project and agents whose reach must be exactly what their work
needs, so `epic:agent-access` grants an agent in these terms rather than inventing its own.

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

Removing a person from the tenant stops their work from starting, and leaves what is already running to finish its step.
Losing a verb stops nothing from starting: the work runs and is refused what it may no longer do, so there is one rule
for what an automation may do, and its failure says what is missing. It is the least a first version can do and still
let an operator cut off a departed employee's work; ending running work can come later.

## Who answers for a chunk (decision:access-model/ingested-work)

**Decider:** product owner

A chunk answers to whoever ingested it until it is promoted, and then to whoever promoted it. Ingesting is putting work
forward and promoting is signing off on it, so the person who released it to the fleet answers for what it does; a chunk
a cadence promotes answers to the cadence's person. Editing a cadence does not take it over, since fixing a schedule
should not make someone answer for all its work, or change what that work may reach.

## Project grants arrive behind one flag (decision:access-model/landing)

**Decider:** engineering

Nothing here removes or narrows a released surface, so every change is additive and no expand-and-contract run is owed.
One hub flag, `project-access`, is off until the epic is whole. It guards the surfaces that can give anyone a reach
other than a built-in role across the tenant: creating, editing, moving, and removing roles, granting in an area,
automation identities, and an invitation's role and project. With none of those, every grant is a carried-over
membership or a built-in role granted tenant-wide. Every such role holds `fleet:view`, so no read is narrowed, no record
is hidden, and a boundary still being built leaks nothing. The check, the narrowed store, and the changed verbs
therefore land unflagged. The flag hides ways to grant and never relaxes the check: turning it off again leaves grants
already made in force. An operator may turn it on in any release that carries it, so the two surfaces that can give a
person less than the tenant, granting in an area and inviting into one, land only after every read, the live stream,
reordering, and the runner's sign-in keep to a project. An identity may be granted in a project before that, and nothing
acts as one until those have landed. The flag is declared off in one tagged release before a later one turns it on.

The person work answers to, the acts recorded, and handover are complete in themselves and land unflagged. The start
check only logs until every place that starts work asks it, work can be handed over, and an operator can see what waits.
Only then does the hub accept `[access] start_check`, so nobody can turn on a check that stops half the starts, or one
they cannot recover from.
