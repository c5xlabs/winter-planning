---
epic: access-model
refinement: outline
status: planned
---

# Access by verb, per area

A standalone epic; its requirements are inline below.

## The problem

A person's reach in a tenant is one word, `guest`, `contributor`, or `admin`, and it holds across every project the
tenant has. An operator who wants a collaborator to run the `winter` backlog, and only watch `blizzard`, cannot say so:
the collaborator is a contributor everywhere or nowhere. As a tenant takes on more projects, and more people work in
only some of them, the one word stops fitting anyone but the owner.

The same gap blocks the agents. `epic:agent-identity` wants work that acts on the hub, such as setting up a cadence for
one project or restarting a stalled chunk, with a reach narrow enough to trust while nobody is watching. Three roles
held tenant-wide cannot describe "may change `blizzard`'s cadences and garden, and nothing else", so an agent could only
be given far more than its work needs.

## The outcome

What anyone may do in a tenant is spelled out as **verbs**, each naming one kind of act: reading work, changing work,
changing a project's configuration, setting up a work source. A **role** is a named set of verbs, and the three roles
people hold today keep exactly their meaning. A person holds a role in an **area**: the whole tenant, or one project.
The collaborator above holds `contributor` in `winter` and `guest` in `blizzard`, and the board shows each project's
work with the controls that role allows.

A project becomes an area of its own. Until now a project has been a lens over the tenant, which anyone in the tenant
could look through (`decision:access-model/project-areas`). A person reaches a project only through a grant that covers
it, and a project they hold no grant in looks to them the way another tenant does: absent.

People and agents are granted in the same terms. An agent's reach is a role in an area, exactly as a member's is, so the
operator reads what an agent may do the way they read what a person may do, and the hub checks both by the same rule.

Every piece of work answers to a person. A chunk, a cadence, and anything either of them starts carry one **accountable
user**, passed down unchanged however deep the chain runs, so the record always names who the work is for. A chunk
answers first to whoever ingested it, and from its promotion on to whoever promoted it: a contributor can put work
forward, and the admin who signs off by promoting it takes it on. Work starts only while that person still belongs to
the tenant and holds what the work needs. An operator who removes a departing employee knows that nothing of theirs
starts again, and if something of theirs ever causes harm, someone was accountable for it.

An automation that should not reach everything its person can runs as a named **automation identity** instead, such as
`blizzard-gardener`, holding a role in an area of its own. The identity narrows what the work may do; it never takes the
person's place as the one accountable for it. An agent outside the fleet is held the same way: a machine's key, or an
assistant such as Grok Bot, can act as an identity of its own instead of as the person who set it up.

## What this epic is not

- A policy language. There are no conditions, exceptions, or deny rules: a grant only ever adds verbs in an area.
- A way across the tenant wall. Every area lies inside one tenant, and nothing here reaches another.
- A change to hub administrators. Creating tenants and naming hub administrators stays as it is today.

## Requirements

### Verbs name the acts (product:verbs)

Every act a person or an agent can take in a tenant falls under exactly one named verb, and the verbs are a fixed set
blizzard defines, not one a tenant extends (`decision:access-model/verb-set`).

Acceptance:

- An operator reading the list of verbs can tell, for any act on the board or the CLI, which verb allows it.
- A person refused an act is told which verb it needed, and in which area.

### Roles bundle verbs (product:roles)

A role is a named set of verbs. `guest`, `contributor`, and `admin` are roles every tenant has, and each allows exactly
what it allows today (`decision:access-model/custom-roles`).

Acceptance:

- A tenant's roles can be listed with the verbs each holds.
- A member whose role is unchanged can do exactly what they could before this epic.

### A role per area (product:area-grants)

A person holds a role in the tenant, in individual projects, or both. A tenant-wide role reaches every project, and a
project role adds to it inside that project, so someone can be a guest across the tenant and an admin of one project. A
member may also hold no tenant-wide role at all, and reach only the projects they are granted.

Acceptance:

- A tenant-wide guest made `admin` of `blizzard` changes `blizzard`'s configuration and only watches `winter`.
- A member granted only `winter` works in `winter` and sees nothing of `blizzard`.

### Projects are areas (product:project-areas)

A project is an area a person reaches only through a grant that covers it. Its work, its events, its garden, and its
configuration are hidden from anyone without one, and asking for any of them answers as if it did not exist
(`decision:access-model/project-areas`).

Acceptance:

- A member with no grant covering a project does not see it in the project picker, on the board, or in events.
- Following a link to that project's chunk shows nothing found, never a refusal.

### The tenant's own records stay the tenant's (product:tenant-records)

Forges, credentials, work sources, repositories, graphs, hosts, and runners belong to the tenant, so creating or
changing one takes a tenant-wide grant. Linking a source or a repository a project may use, and the link's own settings,
belong to the project, so a project's admin manages them for their project
(`decision:access-model/shared-record-visibility`).

Acceptance:

- A project admin links an existing repository to their project and sets the link's branch.
- A project admin's attempt to change the repository itself, or to add a new work source, is refused.

### Granting stays within one's own reach (product:granting)

A tenant's admins grant and revoke roles in any of its areas. A project's admins grant roles in that project. Nobody
grants a verb they do not hold in that area, and nobody changes their own grants.

Acceptance:

- A project admin makes a member a contributor in their project.
- A project admin's attempt to grant a tenant-wide role, or a role in another project, is refused.

### People and agents in one shape (product:one-grant-shape)

What an agent may do is a role in an area, stated and shown the same way a member's grant is, so one check governs both
and the operator reads either at a glance.

Acceptance:

- An agent's grant appears in the same terms as a member's: a role, an area.
- An act a member's grant refuses is refused to an agent holding the same grant.

### Every tenant carries over unchanged (product:carry-over)

Each existing membership becomes the same role held tenant-wide, so on the day this lands nobody gains or loses anything
and every project stays visible to everyone who saw it before. Every chunk and cadence that predates this epic is given
a person to answer to, the one a hub administrator names for its tenant, so no work is left answering to nobody.

Acceptance:

- After the change, every member reaches exactly the projects and acts they reached before it.
- Every chunk and cadence that existed before the change shows a person in its detail.

### Automation identities (product:automation-identities)

An automation identity is a named holder of one role in one area. Work can be declared to run as it, and an access key
(`epic:access-keys`) or a connected assistant (`epic:mcp-server`) can act as it. Only someone who holds that role in
that area may create the identity, change its grant, or set anything to act as it.

Acceptance:

- An admin of `blizzard` creates `blizzard-gardener` holding `contributor` in `blizzard`, and a cadence runs as it.
- A contributor's attempt to set work to run as an identity holding `admin` is refused.
- Narrowing an identity's grant narrows every piece of work that runs as it from its next start.

### Every piece of work answers to a person (product:accountable-user)

A chunk answers to the person who ingested it until it is promoted, and from then on to the person who promoted it
(`decision:access-model/ingested-work`). A cadence answers to its person, and so does every chunk it mints and promotes.
Anything a chunk or a cadence starts, a chunk, a child automation, or their own work in turn, answers to the same person
(`decision:access-model/accountable-user`). The person shows where the work is looked at in detail, never on the board.

Acceptance:

- A contributor ingests a chunk and an admin promotes it; the chunk's detail shows the admin as the person it answers
  to.
- A cadence's detail, and the detail of every chunk it mints, shows the cadence's person.
- A chunk started by an automation that another automation started still shows the person behind the first one.
- No board card shows a person.

### Acts on a chunk name their person (product:acts-by-person)

Every act a person takes on a chunk, from requeueing, restarting, stopping, or completing it to pausing and resuming it,
records the person who took it, and the chunk's detail shows who did what.

Acceptance:

- A chunk's detail shows who paused it and who resumed it.
- A person who renames their sign-in account is still shown as having taken the acts they took before.

### Checked when work starts (product:checked-at-start)

Work starts only while its accountable user still belongs to the tenant and holds the grant the work runs with, whether
that is the person's own or an automation identity's. What is already running carries on to the end of its step
(`decision:access-model/checked-at-start`).

Acceptance:

- When a member is removed, none of their chunks or automations starts again, and an admin can see what is waiting and
  why.
- When a member is demoted below what an automation of theirs needs, it stops starting, and starts again if they regain
  the grant.
- A session already running when its person is removed or demoted finishes its step.

## Open questions

- **Product owner:** Whether an `admin` of every project, holding no tenant-wide role, may manage the tenant's members,
  or whether managing membership always needs a tenant-wide grant.
