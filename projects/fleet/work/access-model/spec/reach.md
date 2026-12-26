# Reach

Verbs, roles, grants, and the one check. Paths are relative to Winter Fleet's `src/winter_fleet/`.

## Domain

```python
# auth_core: shared with the runner and the wire. Permission keeps its name in code; product calls it a verb.
class Permission(StrEnum):
    # the 14 tenant values of today, plus:
    GARDEN_TRIAGE = "garden:triage"
    ROUTINE_EDIT = "routine:edit"
    CADENCE_EDIT = "cadence:edit"
    LINK_EDIT = "link:edit"
    PROJECT_EDIT = "project:edit"
    # the 5 hub-level values stay, outside every role (HUB_PERMISSIONS)

TENANT_ONLY: frozenset[Permission]    # graph:edit config:edit runner:add runner:pause runner:retire analytics:admin
PROJECT_VERBS: frozenset[Permission]  # the other 13
VERB_HELP: Mapping[Permission, str]   # the "What it allows" text of product:verbs; served by GET /api/verbs

# hub/auth/reach.py
type Area = Tenant | Project          # Project(project_id); always inside the request's tenant

@dataclass(frozen=True)
class Role:
    role_id: str                      # rol_<ulid>; rol_<builtin>_<tenant_id> for one the upgrade seeded
    name: str                         # unique among the tenant's live roles
    builtin: Literal["guest", "contributor", "admin"] | None   # how the three were seeded; survives a rename
    verbs: frozenset[Permission]      # for admin: every tenant verb, computed, never stored
    revision: int

@dataclass(frozen=True)
class Grant:                          # at most one per (holder, area)
    holder: UserId | IdentityId
    area: Area
    role: Role

@dataclass(frozen=True)
class Reach:
    tenant: frozenset[Permission]
    projects: Mapping[ProjectId, frozenset[Permission]]   # tenant-only verbs in a project grant are dropped here

    def verbs_in(self, area: Area) -> frozenset[Permission]: ...   # Project(p): tenant ∪ projects[p]
    def allows(self, verb: Permission, area: Area) -> bool: ...    # a tenant-only verb counts at Tenant alone
    def covers(self, project: ProjectId) -> bool: ...              # verbs_in(Project(p)) is not empty
    def where(self, verb: Permission) -> AllProjects | frozenset[ProjectId]: ...   # AllProjects: held at Tenant
    def includes(self, other: Reach) -> bool: ...                  # other's verbs ⊆ self's, in every area

    # engineering:reach-is-the-overlap
    def meet(self, other: Reach) -> Reach: ...
        # tenant      = self.tenant ∩ other.tenant
        # projects[p] = self.verbs_in(p) ∩ other.verbs_in(p), for every p either side names

@dataclass(frozen=True)
class AutomationIdentity:
    identity_id: str                  # aid_<ulid>
    name: str                         # unique among the tenant's live identities
    grant: Grant                      # exactly one

@dataclass(frozen=True)
class Principal:                      # replaces ResolvedIdentity on every tenant route
    user_id: UserId                   # the accountable person, whoever or whatever is calling
    via: Via                          # Session here; AccessKey, Connection and Agent arrive with their epics
    identity: AutomationIdentity | None
    reach: Reach                      # already met with the identity's grant and the credential's own limit
    hub_permissions: frozenset[Permission]   # a hub administrator's
```

`OPERATOR` under `auth.mode = "none"` is a `Principal` whose `user_id` is the literal `operator`, via `Session`, with
every verb at `Tenant` (`product:no-sign-in`).

## The check

```python
# engineering:one-check. The only code that compares a verb with a reach.
class Access:                                   # request-scoped
    principal: Principal
    def require(self, verb: Permission, area: Area) -> None: ...
    # a verb held in no area                      -> the 403 below, before anything is read. Its area is "tenant" for a
    #                                              tenant gate and "project" for any other, since none is located yet
    # allowed                                   -> record the check on the span, return
    # Project(p) and not reach.covers(p)        -> the 404 of that record kind, as for an id that does not exist
    # otherwise                                 -> 403 permission_required {verb, area: "tenant" | "project" | project slug}

# Each tenant route declares exactly one gate; a census test fails a route with none or two.
gate(verb)                        # at Tenant
gate(verb, at=project_path)       # {project} in the path
gate(verb, at=of_chunk)           # the chunk's project; siblings: of_question, of_decision, of_proposal, of_finding,
                                  # of_routine, of_scope, of_cadence, of_work_item, of_link
gate(verb, at=anywhere)           # lists and streams: 403 only if held nowhere, then narrowed to reach.where(verb)
gate(verb, at=each_of(of_finding))   # every record the body names. One the caller cannot see answers as a missing one
gate(verb, at=of_flow)            # the projects that link the flow's repository
gate(verb, at=the_calls_project)  # a deprecated route that names no project: the only one the caller sees
gate(user:manage, or_hub=membership:grant-any)   # tenant; also any holder of membership:grant-any, member or not
gate(verb, at=in_body)            # ingest and creation: the project the body names, or the one its chunk or its work
                                  # items belong to, read through narrowed stores
member()                          # a signed-in member's own things, whatever their role; refuses any via but Session
member(else_=gate(…))             # the record is the caller's own: member(). Otherwise: that gate
```

An `of_*` locator reads one row through stores narrowed to the projects the principal's reach covers
([visibility.md](./visibility.md)). Every gate judges in one order: a verb the caller holds in no area answers 403
before anything is read, as today; then the record or the body's project is located, and a missing or hidden one answers
as missing; then the verb is compared in that area. Runner and host credentials keep their own gates and never pass this
one. `TenantBoundAdmitting` and `require_hub` stay as they are. A deprecated route takes the gate of the route that
replaces it. A call that names no project means the only one its caller can see, and `project_required` lists those they
can see, so a hidden project changes neither answer.

A refusal keeps its released type, `urn:blizzard:problem:permission-required`, and gains `verb` and `area`. Its `detail`
reads `needs <verb> in <area>`, which every client already prints.

A second verb is asked for beside the gate in these cases only:

| Act                                                         | Also needs                                                   |
| ----------------------------------------------------------- | ------------------------------------------------------------ |
| Create or edit a cadence so that a chore promotes its chunk | `chunk:control` in the project                               |
| Retire an urgency and move its open chunks to another       | `chunk:control` across the tenant, as today                  |
| Declare a dependency between two chunks                     | `fleet:view` where the prerequisite is                       |
| Apply a configuration file                                  | Each planned write's own verb ([surfaces.md](./surfaces.md)) |

## Verbs on today's routes

Only the routes whose gate changes; every other route keeps its verb and gains an area.

| Act                                                                    | Gate today        | Gate                                                 |
| ---------------------------------------------------------------------- | ----------------- | ---------------------------------------------------- |
| Read the backlog                                                       | `queue:reorder`   | `fleet:view`, anywhere                               |
| Group chunks                                                           | `queue:reorder`   | `chunk:control`, every named chunk's project         |
| Create a work item                                                     | `chunk:control`   | `chunk:ingest`, the item's project                   |
| Accept, pass on, edit, or create a proposal; settle a finding          | `chunk:control`   | `garden:triage`, its project                         |
| Create, edit, retire, or enable a routine or a scope                   | `graph:edit`      | `routine:edit`, its project                          |
| Create, edit, retire, or enable a cadence                              | `graph:edit`      | `cadence:edit`, its project                          |
| Link a work source or repository to a project                          | `config:edit`     | `link:edit`, tenant; checked before the name is read |
| Edit or remove a link, or a project's landing order                    | `config:edit`     | `link:edit`, the project                             |
| Edit a project's workspace checks                                      | `config:edit`     | `project:edit`, the project                          |
| Edit a link's checks                                                   | `config:edit`     | `link:edit`, the project                             |
| Create a project                                                       | `config:edit`     | `project:edit`, tenant                               |
| Edit a project                                                         | `config:edit`     | `project:edit`, the project                          |
| Add a host, renew its token, or place a runner under it or take it out | `runner:retire`   | `runner:add`, tenant                                 |
| List forges, credentials, secret names, hosts, runners, settings       | `fleet:view`      | `fleet:view`, tenant                                 |
| Read subscriptions, the environment timeline, or a runner's next claim | `fleet:view`      | `fleet:view`, tenant                                 |
| Read a transcript from the environment timeline                        | `transcript:read` | `transcript:read`, tenant                            |

## Granting

```python
# hub/auth/grants.py. Judged inside the identity unit, on rows that unit read (as TenantMembers.change does today).
def grant_refusal(actor: Principal, subject: Holder, area: Area, to: Role | None) -> GrantRefusal | None:
    # First, for everyone: today's MembershipRoleRefused, for a built-in name that is no membership's role.
    # A holder of membership:grant-any changing a tenant-wide grant or removing a member is judged by OwnGrant and
    # LastAdmin alone, and may name a person who is no member yet, as today.
    # Everyone else, in order; the first that applies
    # OwnGrant         subject is actor.user_id or actor.identity
    # VerbNeeded       not actor.reach.allows(user:manage, area)
    # NotAMember       subject is a person with no membership in the tenant
    # OutranksActor    subject.reach.verbs_in(area) ⊄ actor.reach.verbs_in(area)
    # BeyondActor      to is not None and to's verbs that count in area ⊄ actor.reach.verbs_in(area)
    # LastAdmin        the subject holds admin at Tenant, the change takes it away, and no other member holds it

def invitation_refusal(actor, role, area) -> GrantRefusal | None:
    # issue, edit, revoke: VerbNeeded and BeyondActor, which a holder of membership:grant-any is excused, as above

def accepted(existing: Role | None, invited: Role) -> Role:   # decision:access-model/invite-a-member; in one area
    # none yet -> invited. Otherwise invited only when its verbs there include every one of existing's, else existing.
    # An invitation into a project touches that project's grant alone. One to the tenant, accepted by a member, changes
    # nothing, as today.

def removal_refusal(actor, member) -> GrantRefusal | None:
    # user:manage at Tenant; OwnGrant; OutranksActor over the member's whole reach; LastAdmin

def role_edit_refusal(actor, role, verbs) -> GrantRefusal | None:
    # user:manage at Tenant; BuiltinAdmin; every verb added or taken away is one the actor holds at Tenant

def identity_refusal(actor, role, area) -> GrantRefusal | None:
    # OwnGrant when identity is actor.identity; then
    # create, regrant, remove: user:manage in area; every verb of role that counts in area held by the actor there,
    # for both the grant it has and the one it would get

def may_act_as(actor, identity) -> bool:
    # every verb of the identity's grant held by the actor in its area. Asked when something is set to act as it, never
    # again afterwards (decision:access-model/both-allow)
```

A membership says a person belongs to the tenant; grants say what they reach there. A member may hold none. Revoking a
project grant, even a member's only one, never ends the membership. Ending a membership revokes every grant its person
holds in the tenant, in the same unit, and a grant whose person holds no membership counts for nothing.

```python
def move_role(actor, source: Role, target: Role) -> Moved:   # engineering:role-move-atomic
    # One identity unit. Holders: grants of people and identities, live invitations, and live keys.
    # Judge every holder by grant_refusal, the actor's own grant included. Any refusal: write nothing and answer 409
    # role_move_refused with every refused holder and its reason. Otherwise rewrite each, its area unchanged.

def remove_role(actor, role) -> None:   # refused with 409 role_in_use {holders} while anything holds it
```

After a commit that changes what a person, an identity, or a role reaches, the hub ends every open event stream whose
principal it changed, whatever credential opened it. The broker registers a stream under its user, its identity, and its
credential, then reads the reach again, so a change committed while the stream was opening is not missed. Clients
reconnect and are narrowed afresh.

## Runner sign-in

```text
engineering:runner-sign-in. The federation token (60 s, RS256) gains a claim and is minted only for a member whose reach
allows fleet:view at Tenant; anyone else gets today's refusal of an unknown client.

  role   "guest" | "contributor" | "admin"   the built-in role's original name; "guest" for a role the tenant defined
  verbs  ["fleet:view", "chunk:control", …]  the verbs held at Tenant, sorted

A runner that predates `verbs` reads `role`, always one it knows. A runner that reads `verbs` ignores `role`. The
runner's own [auth] policy still comes first: a superuser, a user, or a default role it names replaces the token's
verbs with that role's, as it replaces the token's role today.

decision:access-model/runner-session. A session lasts auth.session_seconds, 8 hours by default, as today, and keeps the
token's `sub`. What changes is that the host checks the person with the hub again while it lasts. Its store holds, for
each person, when the hub last confirmed them and with which verbs, and when it last refused them, so a restart forgets
neither. A sign-in counts as a confirmation. By the time since the last one:
  under 10 minutes     -> served
  10 to 15 minutes     -> served, and the hub is asked meanwhile, once however many requests come
  15 minutes or more   -> the hub is asked first
  none recorded        -> the hub is asked first, and without an answer nothing is served

  POST /api/fleet/sign-ins/confirm {user_id}      runner or host credential; the credential's tenant
  200 {username, role, verbs}                     a member whose reach allows fleet:view at Tenant
  403 sign-in-ended                               anyone else
  401, or any other 403                           the credential itself is refused: revoked, or its runner or host retired

The answer decides:
  200               its verbs replace those held for the person
  sign-in-ended     every session the person began before it ends, for good; a new sign-in starts afresh
  credential        every session on the host ends the same way, with no grace
  404               a hub that predates the route: the session lasts as it does today
  anything else,    no answer. The last verbs serve until one hour after the last confirmation. Then nothing is served
  or none           until the hub answers, and the page says so

An ask without an answer is not repeated for 30 seconds, for anyone on the host. Until the hub answers again, later asks
go out behind the page and requests are answered at once from what is recorded, so an outage holds up only the requests
waiting on its first ask. A live stream asks by the same rules while it is open, and ends when its session does.

A registered host reads sessions, under its recorded identity, while the hub is unreachable and before the first answer
after a restart, as well as once answered. While the hub refuses the host, answers as another, or predates hosts, it
reads none, as today. A new sign-in still needs an answered report.

So a lost grant is felt within 15 minutes while the hub answers, up to an hour after the last confirmation while it
cannot be reached, and at its expiry for a session minted before this, which keeps no `sub`.
```

## Spans

| Attribute                      | On                        | Value                                                                                |
| ------------------------------ | ------------------------- | ------------------------------------------------------------------------------------ |
| `blizzard.caller`              | Every gated request       | As today: `board`, `operator`, `runner`, `worker`. Later epics add their own value   |
| `blizzard.automation_identity` | A caller with an identity | The identity's name                                                                  |
| `blizzard.verb`                | Every gated request       | The verb the gate names, or the one refused; absent for `member()`, which names none |
| `blizzard.allowed`             | Every gated request       | Boolean; false when `Access` refuses a verb and for a record hidden from the caller  |

`Access` stamps all four (`engineering:caller-on-spans`); a runner's or host's own request never passes it and keeps
today's caller stamp. A record that does not exist leaves the gate's allowance standing, and so does a refusal by
[granting's](#granting) own rules. They take the prefix the trace dictionary uses when they land, which
`epic:winter-rebrand/trace-names` changes for every attribute at once. They join `contracts/traces/dictionary.json` as
additions, so the trace schema version stays.
