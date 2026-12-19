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

The same gap blocks the agents. `epic:agent-access` wants work that acts on the hub, such as setting up a cadence for
one project or restarting a stalled chunk, with a reach narrow enough to trust while nobody is watching. Three roles
held tenant-wide cannot describe "may change `blizzard`'s cadences and garden, and nothing else", so an agent could only
be given far more than its work needs.

## The outcome

What anyone may do in a tenant is spelled out as **verbs**, each naming one kind of act: reading work, changing work,
changing a project's configuration, setting up a work source. A **role** is a named set of verbs. Every tenant starts
with the three roles people hold today, meaning what they mean now, and may define more of its own. A person holds a
role in an **area**: the whole tenant, or one project. The collaborator above holds `contributor` in `winter` and
`guest` in `blizzard`, and the board shows each project's work with the controls that role allows.

A project becomes an area of its own. Until now a project has been a lens over the tenant, which anyone in the tenant
could look through (`decision:access-model/project-areas`). A person reaches a project only through a grant that covers
it, and a project they hold no grant in looks to them the way another tenant does: absent.

People and agents are granted in the same terms. An agent's reach is a role in an area, exactly as a member's is, so the
operator reads what an agent may do the way they read what a person may do, and the hub checks both by the same rule.

Every piece of work answers to a person. A chunk, a cadence, and anything either of them starts carry one **accountable
user**, passed down unchanged however deep the chain runs, so the record always names who the work is for. A chunk
answers first to whoever ingested it, and from its promotion on to whoever promoted it: a contributor can put work
forward, and the admin who signs off by promoting it takes it on. Work starts only while that person still belongs to
the tenant, and does only what they may still do. An operator who removes a departing employee knows that nothing of
theirs starts again, and if something of theirs ever causes harm, someone was accountable for it.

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
blizzard defines, not one a tenant extends (`decision:access-model/verb-set`). Some can be held in a project or across
the tenant:

| Verb              | What it allows                                                                                  |
| ----------------- | ----------------------------------------------------------------------------------------------- |
| `fleet:view`      | See work, the queue, the backlog, events, the garden, and configuration.                        |
| `transcript:read` | Read what a worker saw and did, and the analytics drawn from it.                                |
| `chunk:ingest`    | Put work forward: ingest a chunk, or create a work item.                                        |
| `chunk:control`   | Promote, pause, resume, requeue, restart, stop, complete, and edit work, and run a routine now. |
| `question:answer` | Answer a question a worker asked.                                                               |
| `gate:resolve`    | Decide an open gate.                                                                            |
| `queue:reorder`   | Change the order of the queue and the backlog.                                                  |
| `garden:triage`   | Accept, pass on, and edit garden proposals, and settle findings.                                |
| `routine:edit`    | Change routines and the scopes they sweep.                                                      |
| `cadence:edit`    | Change cadences.                                                                                |
| `link:edit`       | Change a project's links to work sources and repositories.                                      |
| `project:edit`    | Change a project's own settings; held tenant-wide, create a project.                            |
| `user:manage`     | Grant and revoke roles; held tenant-wide, invite members and define roles.                      |

The rest act on what the tenant owns, so they count only when held tenant-wide:

| Verb              | What it allows                                                                            |
| ----------------- | ----------------------------------------------------------------------------------------- |
| `graph:edit`      | Change graphs.                                                                            |
| `config:edit`     | Change forges, credentials, secrets, work sources, repositories, urgencies, and settings. |
| `runner:add`      | Add a runner or renew its token.                                                          |
| `runner:pause`    | Pause and resume a runner.                                                                |
| `runner:retire`   | Retire and reinstate runners and hosts, and revoke their tokens.                          |
| `analytics:admin` | Rebuild analytics.                                                                        |

A cadence that promotes the work it mints takes `chunk:control` to set up as well as `cadence:edit`, so nobody releases
work through a cadence that they could not release by hand (`decision:access-model/promote-verb`).

Acceptance:

- An operator reading the list of verbs can tell, for any act on the board or the CLI, which verb allows it.
- A person refused an act is told which verb it needed, and in which area.
- A person holding `fleet:view` and not `queue:reorder` sees the backlog in its order, and cannot change the order.
- An agent holding only `fleet:view` and `garden:triage` accepts a garden proposal, and is refused when it tries to
  change a cadence or pause a chunk.

### Roles bundle verbs (product:roles)

A role is a named set of verbs, and a tenant's roles are its own to define (`decision:access-model/custom-roles`). Every
tenant starts with three, `guest`, `contributor`, and `admin`, each allowing what it allows today. `admin` always holds
every verb and cannot be changed or removed, so a tenant can never lock itself out. Changing a role changes the reach of
everyone who holds it.

A role belongs to the one tenant that defined it. A person in several tenants holds a separate grant in each, and two
tenants that each define a `gardener` share nothing but the word.

A role still in use cannot be removed. The refusal names everything that holds it, members, invitations not yet
accepted, automation identities, and access keys, so the operator moves them to another role first and nobody loses
their reach as a side effect (`product:role-replacement`).

The verbs each role starts with, and where each verb can be held:

| Verb              | Held in           | `guest` | `contributor` | `admin` |
| ----------------- | ----------------- | :-----: | :-----------: | :-----: |
| `fleet:view`      | project or tenant |    ✓    |       ✓       |    ✓    |
| `transcript:read` | project or tenant |         |       ✓       |    ✓    |
| `chunk:ingest`    | project or tenant |         |       ✓       |    ✓    |
| `chunk:control`   | project or tenant |         |       ✓       |    ✓    |
| `question:answer` | project or tenant |         |       ✓       |    ✓    |
| `gate:resolve`    | project or tenant |         |       ✓       |    ✓    |
| `queue:reorder`   | project or tenant |         |       ✓       |    ✓    |
| `garden:triage`   | project or tenant |         |       ✓       |    ✓    |
| `routine:edit`    | project or tenant |         |               |    ✓    |
| `cadence:edit`    | project or tenant |         |               |    ✓    |
| `link:edit`       | project or tenant |         |               |    ✓    |
| `project:edit`    | project or tenant |         |               |    ✓    |
| `user:manage`     | project or tenant |         |               |    ✓    |
| `graph:edit`      | tenant only       |         |               |    ✓    |
| `config:edit`     | tenant only       |         |               |    ✓    |
| `runner:add`      | tenant only       |         |               |    ✓    |
| `runner:pause`    | tenant only       |         |               |    ✓    |
| `runner:retire`   | tenant only       |         |               |    ✓    |
| `analytics:admin` | tenant only       |         |               |    ✓    |

Acceptance:

- A tenant's roles can be listed with the verbs each holds.
- A tenant's admin defines a `gardener` role holding `fleet:view` and `garden:triage`, and grants it in one project.
- An attempt to change or remove `admin` is refused.
- A member whose role holds `chunk:ingest` and not `chunk:control` ingests a chunk, and is refused when they try to
  promote it.
- A person who is `admin` in one tenant and `guest` in another changes work in the first and only watches in the second.
- Changing `gardener` in one tenant changes nobody's reach in another.
- Removing a role that a member and an automation identity hold is refused, naming both. Once they are moved to another
  role, it can be removed.

### Everyone on a role moves together (product:role-replacement)

An operator can move everything that holds one role to another in a single act: members, invitations not yet accepted,
automation identities, and access keys. All of it moves or none of it does, and each keeps the area it had. An
invitation's link still works and admits its person with the new role, and an invitation's role can be changed on its
own as well. The limits on granting hold here too (`product:granting`): nobody moves others to a role with a verb they
do not hold themselves, and nobody moves their own grant.

Acceptance:

- An admin moves everyone on `gardener` to `contributor`. Someone who held `gardener` in `winter` is a `contributor` in
  `winter`, and `gardener`, now unused, can be removed.
- A person opens an invitation link sent before the move and joins with the new role.
- When any one holder cannot be moved, nothing moves, and the operator is told which and why.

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
belong to the project, so a project's admin manages them for their project. A member who holds only project grants sees
the work sources and repositories their projects link, and the tenant's graphs, which every project shares. Forges,
credentials, the names of secrets, hosts, and runners show only to someone with a tenant-wide grant
(`decision:access-model/shared-record-visibility`).

Acceptance:

- A project admin links an existing repository to their project and sets the link's branch.
- A project admin's attempt to change the repository itself, or to add a new work source, is refused.
- A member granted only `winter` sees the repositories `winter` links and every graph, and no runner, credential, or
  repository that only `blizzard` links.

### Granting stays within one's own reach (product:granting)

A tenant's admins grant and revoke roles in any of its areas. A project's admins grant roles in that project. Nobody
grants a verb they do not hold in that area, whether by granting a role or by adding the verb to one, and nobody changes
their own grants. Managing the tenant's members always takes a tenant-wide grant, even from someone who is an admin of
every project (`decision:access-model/members-tenant-wide`).

Acceptance:

- A project admin makes a member a contributor in their project.
- A project admin's attempt to grant a tenant-wide role, or a role in another project, is refused.
- An admin of every project who holds no tenant-wide role is refused when they try to invite or remove a member.

### People and agents in one shape (product:one-grant-shape)

What an agent may do is a role in an area, stated and shown the same way a member's grant is, so one check governs both
and the operator reads either at a glance.

Acceptance:

- An agent's grant appears in the same terms as a member's: a role, an area.
- An act a member's grant refuses is refused to an agent holding the same grant.

### Every tenant carries over unchanged (product:carry-over)

Each existing membership becomes the same role held tenant-wide, so on the day this lands nobody loses anything and
every project stays visible to everyone who saw it before. The one thing anybody gains is that a guest can see the
backlog in its order, where before they saw its chunks and not the list. Every chunk and cadence that predates this epic
is given a person to answer to, the one a hub administrator names for its tenant, so no work is left answering to
nobody.

Acceptance:

- After the change, every member reaches exactly the projects and acts they reached before it, and guests also see the
  backlog.
- Every chunk and cadence that existed before the change shows a person in its detail.

### Automation identities (product:automation-identities)

An automation identity is a named holder of one role in one area. Work can be declared to run as it, and an access key
(`epic:access-keys`) or a connected assistant (`epic:mcp-server`) can act as it. Only someone who holds every verb of
that role in that area may create the identity, change its grant, or set anything to act as it.

Whatever acts as an identity does only what both the identity and the person it answers to may do
(`decision:access-model/both-allow`). Adding to an identity therefore stops nothing that already acts as it, and never
hands anyone a reach their person lacks: each use carries on with what it had, and gains the addition only if its person
holds it. Whoever adds to an identity, directly or by adding a verb to its role, is told whose work will not gain the
addition.

Acceptance:

- An admin of `blizzard` creates `blizzard-gardener` holding `contributor` in `blizzard`, and a cadence runs as it.
- A contributor's attempt to set work to run as an identity holding `admin` is refused.
- Narrowing an identity's grant narrows every piece of work that runs as it from its next start.
- A member who lacks `routine:edit` has a cadence running as an identity, and an admin adds `routine:edit` to that
  identity. The cadence keeps starting, its work is refused a change to a routine, and the admin was told before saving
  that this cadence would not gain it.
- The member is later granted `routine:edit`, and the cadence's work can change a routine from its next start.

### Access is managed on the board (product:access-on-the-board)

The board's settings hold everything this epic lets an operator grant. Roles show as a grid, the tenant's roles across
the top and the verbs down the side, so what each role allows reads at a glance and is changed in place. Members show
every grant they hold, each a role and an area, and automation identities show theirs beside what acts as them. A change
to a role's verbs or an identity's grant shows whom it affects before it is saved. Someone who manages only a project
finds the same members and identities, kept to that project, and sees the roles without being able to change them.

Acceptance:

- A tenant admin creates a role, ticks its verbs, renames it, and removes it, and sees who holds it.
- `admin` shows in the grid and cannot be changed, and neither can a verb the person looking does not hold.
- A tenant admin makes a member a `contributor` in `winter` alone, and the member's entry shows that role and area.
- Before a change to a role's verbs is saved, the operator sees the members and identities whose reach it changes.
- A project admin sees only their project's grants and identities, and cannot change a role.

### Access is managed from the CLI (product:access-from-the-cli)

Everything the board lets an operator do with roles, members, and automation identities can be done from the CLI, under
the same limits, so access can be set up by a script as well as by hand.

Acceptance:

- The CLI lists every verb with what it allows, and every role with the verbs it holds.
- An operator creates a role, adds a verb to it, takes one away, and removes it.
- An operator moves everyone on one role to another with one command.
- An operator grants and revokes a member's role in the tenant or in one project.
- An operator creates an automation identity, changes its grant, removes it, and lists what acts as it.
- A change the board would warn about prints the same warning before it is made.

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

Work starts only while its accountable user still belongs to the tenant. A person who stays and loses a verb does not
stop their work: it starts as before, and an act it may no longer take is refused when it tries. What is already running
carries on to the end of its step (`decision:access-model/checked-at-start`).

Acceptance:

- When a member is removed, none of their chunks or automations starts again, and an admin can see what is waiting and
  why.
- When a member loses a verb their automation uses, the automation still starts, and is refused that act with the verb
  it needed named. Once the member regains the verb, the act succeeds from the automation's next start.
- A session already running when its person is removed or loses a verb finishes its step.
