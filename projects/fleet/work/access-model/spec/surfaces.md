# Surfaces

## HTTP

All under `/api`, in the request's tenant. Mutations are judged by [reach.md](./reach.md) §Granting. Refusals are RFC
7807 problems; `type` is `urn:blizzard:problem:<slug>`.

| Method and path                         | Gate                          | Body → answer                                                               |
| --------------------------------------- | ----------------------------- | --------------------------------------------------------------------------- |
| `GET /verbs`                            | `fleet:view`, anywhere        | `[{verb, help, held_in: "project" \| "tenant"}]`                            |
| `GET /roles`                            | `user:manage`, anywhere       | `[RoleView]`; holders only to a tenant-wide `user:manage`                   |
| `GET /roles/verbs`                      | `user:manage`, anywhere       | Same catalogue as `GET /verbs`, for the role grid                           |
| `GET /roles/projects`                   | `user:manage`, anywhere       | `[{project_id, slug, name}]`, only projects the caller manages              |
| `POST /roles`                           | `user:manage`, tenant         | `{name, verbs}` → 201 `RoleView`                                            |
| `PATCH /roles/{role_id}`, `If-Match`    | `user:manage`, tenant         | `{name?, add?, remove?}` → `RoleView`; 409 `revision-conflict`              |
| `DELETE /roles/{role_id}`               | `user:manage`, tenant         | 204; 409 `role-in-use {holders}`                                            |
| `POST /roles/{role_id}/moves`           | `user:manage`, tenant         | `{to_role_id}` → `{moved: HolderCounts}`; 409 `role-move-refused {holders}` |
| `GET /members?project=`                 | `user:manage`, anywhere       | `[MemberView]`; a project's manager sees that project's grants and holders  |
| `PUT /members/{user}`                   | `user:manage`, tenant, or_hub | `{role}`: the tenant-wide grant, by built-in name or role id                |
| `PUT /members/{user}/grants/{area}`     | `user:manage`, the area       | `{role_id}` → `MemberView`                                                  |
| `DELETE /members/{user}/grants/{area}`  | `user:manage`, the area       | 204                                                                         |
| `GET /members/{user}/work`              | `user:manage`, tenant         | `{chunks: int, cadences: int}`, not finished                                |
| `DELETE /members/{user}?hand_to={user}` | `user:manage`, tenant, or_hub | 204: removes the person from the tenant                                     |
| `POST /handovers`                       | `user:manage`, tenant         | `{from_user_id, to_user_id}` → `{chunks, cadences}`                         |
| `GET /chunks?awaiting_person=true`      | `fleet:view`, anywhere        | As the chunk list                                                           |
| `GET /invitations`                      | `user:manage`, tenant, or_hub | gains each one's `role_id` and `project_id`                                 |
| `POST /invitations`                     | `user:manage`, tenant, or_hub | gains `role_id`, `project_id`; names exactly one of `role` and `role_id`    |
| `PATCH /invitations/{id}`               | `user:manage`, tenant, or_hub | `{role_id}`; 409 once accepted, revoked, or expired                         |
| `GET /identities`                       | `user:manage`, anywhere       | `[IdentityView]`                                                            |
| `POST /identities`                      | `user:manage`, the area       | `{name, role_id, area}` → 201                                               |
| `PATCH /identities/{id}`                | `user:manage`, both areas     | `{name?, role_id?, area?}`                                                  |
| `DELETE /identities/{id}`               | `user:manage`, the area       | 204; 409 `identity-in-use {users}` (`assume:identity-in-use`)               |
| `GET /chunks/{id}/acts`                 | `fleet:view`, the chunk       | `?cursor=&limit=` → `ActPageView`, newest first                             |
| `POST /admin/tenants/{id}/carry-over`   | hub `tenant:admin`            | `{user_id}`: moves everything whose newest cause is `carried-over`          |

`{user}` is a user id or an exact username (`assume:grant-by-username`). `{area}` is `tenant` or a project's id or slug,
and always means the tenant when it reads `tenant`: a project with that slug is named by its id. The CLI turns
`--project` into the id before it calls. A project the caller cannot reach is a 404 in either place.

`GET /roles/verbs` and `GET /roles/projects` require `project-access`. A manager needs no `fleet:view` grant for either.

With `project-access` off, a request to `POST /invitations` or `PUT /members/{user}` that carries `role_id`,
`project_id`, or a role's id is refused with the flag's own answer rather than read without the field: an invitation to
one project must never become one to the whole tenant. This is an exception to `bzh:flag-hides-behavior`, which reads
such a field as absent, and holds from the change that declares the flag.

`guest`, `contributor`, and `admin` stay the names of the built-in roles: no other role takes one, even after that role
is renamed or removed, because released clients send them. A request that names a built-in role by such a word means
that role under whatever name it has now, and answers `422 role-not-found` once it is removed.

```python
class RoleView(WireModel):
    role_id: str; name: str; builtin: str | None; verbs: list[Permission | Unrecognized]; revision: int
    editable: list[Permission]          # the verbs this caller may tick or clear; empty for admin
    holders: RoleHolders | None         # members, invitations, identities, keys: each {id, name, area}

class GrantView(WireModel):
    area: AreaRef                       # {kind: "tenant"} | {kind: "project", project_id, slug, name}
    role: RoleRef                       # {role_id, name}
    assignable_role_ids: list[str]      # what the caller may change it to
    revocable: bool

class MemberView(WireModel):            # additions
    grants: list[GrantView]
    removable: bool
    can_hand_to: bool = False          # eligible to take another member’s work, independent of project-access
    # `role` stays, never null, here and in `InvitationView`, `MeTenant`, and `MeResponse` once a tenant is resolved: the
    # tenant-wide role's built-in name, else `pending`, the released word for a role that allows nothing

class IdentityView(WireModel):
    identity_id: str; name: str; grant: GrantView; used_by: list[UseRef]; usable: bool   # may_act_as for this caller

class MeResponse(WireModel):            # additions; `role` and `permissions` stay, and describe the tenant-wide grant
    grants: list[GrantRef]              # {area, role}
    reach: ReachView                    # {tenant: [verb], projects: {project_id: [verb]}}
    sign_in: bool                       # false under auth.mode = "none"

class ChunkDetail(WireModel):           # additions
    accountable: PersonRef | None = None         # {user_id, name}; null only from a hub that predates it
    accountable_history: list[AccountableView] = []   # {person, cause, at}, newest first
    awaiting_person: AwaitingPersonView | None = None   # in ChunkSummary too
    blocked_elsewhere: bool = False     # in ChunkSummary too; absent from a hub that predates it, like the rest

class ActView(WireModel):
    act_id: str; at: str; kind: str; verb: Permission | Unrecognized | None
    subject: SubjectRef                 # {kind, id, name}, the name as it was then
    person: PersonRef | None            # null when a runner acted and named nobody
    identity: IdentityRef | None        # {identity_id, name}, the name as it was then
    via: str; via_name: str | None      # open: later epics add kinds. A runner's name only with the tenant-wide view

class ActPageView(WireModel):
    entries: list[ActView]; next_cursor: str | None    # the last entry's act_id; null on the last page
```

`CadenceView` gains `accountable`, in its detail only, and `awaiting_person` ([work.md](./work.md) §Starting a step).
`GET /me` reads each tenant's grants on a `StoreScope` of its own, one for each membership in `membership_facts`.
`MeTenant.permissions`, `ChunkSummary`, and the SSE payloads carry no person.

## Applying a file

```python
# After ConfigAuthoring has made its plan and before it opens its transaction. A record the file leaves unchanged plans
# no write and needs no verb. A cadence's right to promote is asked of its own project, not once for the file.
VERB_OF: Mapping[RecordKind, tuple[Permission, AreaOf]] = {
    WORK_SOURCE, SECRET, REPOSITORY, FORGE, CREDENTIAL, REPOSITORY_CHECKS,
    URGENCY, URGENCY_ORDER, TENANT_SETTINGS:   (config:edit, tenant),
    PROJECT:                                   (project:edit, tenant to create, else the project),
    PROJECT_SOURCE_LINK, PROJECT_REPOSITORY_LINK: (link:edit, tenant to create, else the project),
    LANDING_ORDER:                             (link:edit, the project),   # the plan's positions, which are no write
    WORKSPACE_CHECKS:                          (project:edit, the project),
    LINK_CHECKS:                               (link:edit, the project),
    SCOPE, ROUTINE:                            (routine:edit, the project),
    CADENCE:                                   (cadence:edit, the project),   # and chunk:control when it promotes
}
```

`POST /config/apply` takes `gate(fleet:view, at=anywhere)` and then this table. Before any name in the file is looked
up, a caller with neither `fleet:view` nor the section's verb at the tenant is refused every section of forges,
credentials, secrets, hosts, runners, and settings the file declares, and names that link a project are looked up
through the narrowed reads, so a hidden record and a missing one answer alike. One missing verb rolls the file back and
answers `403 apply-verbs-needed {needed: [{section, key, verb, area}]}`, listing every one. A project the caller cannot
reach is planned as a creation, so it answers the same as a name nobody uses.

## CLI

Added to `winter hub` alone. The Python client, `blizzard hub`, leaves in 0.9 and gains nothing
(`decision:access-model/new-commands`), so the parity suite lists these commands and options as the native client's own.
Its existing commands go on working against the same routes.

```text
winter hub verb list
winter hub role list | show ROLE
winter hub role create NAME --verb VERB...
winter hub role edit ROLE [--name NAME] [--add VERB]... [--remove VERB]...
winter hub role move FROM_ROLE TO_ROLE
winter hub role delete ROLE
winter hub member list [--project P]
winter hub member grant USER ROLE [--project P]          # without --project: tenant-wide, as today
winter hub member revoke USER --project P | --tenant-role # one grant; the person stays a member
winter hub member revoke USER [--hand-to USER]           # as today: removes the person from the tenant
winter hub member work USER
winter hub handover FROM_USER TO_USER
winter hub invite create … --role ROLE [--project P]
winter hub invite edit INVITATION --role ROLE
winter hub identity list | show NAME                     # show lists what acts as it
winter hub identity create NAME --role ROLE [--project P]
winter hub identity edit NAME [--name NAME] [--role ROLE] [--project P | --tenant-wide]
winter hub identity delete NAME
winter hub chunk acts CHUNK
winter hub admin carry-over --tenant T USER
```

`chunk list` gains `--awaiting-person`. `ROLE` is a name or an id, and no longer a fixed choice. Every command takes
`--json`. A 403 prints the verb and the area: `Error: needs cadence:edit in blizzard`.

## Board

| Route                    | Holds                                                                                                                                                             |
| ------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `settings/roles`         | The grid: roles across, verbs down. A cell outside `editable` is disabled. Create, rename, move, and remove, with each role's holders                             |
| `settings/members`       | Each member's grants; add, change, or revoke one. Removing a member shows `GET /members/{user}/work` and asks who takes it over, with "leave it waiting" a choice |
| `settings/identities`    | Each identity's grant and what acts as it                                                                                                                         |
| Chunk and cadence detail | The person, the history of who had it, and the chunk's acts                                                                                                       |

Controls follow `can(verb, projectId?)` over `MeResponse.reach`, and over `permissions` for a hub-level one, which
replaces `hasPermission`, and the server's own `editable`, `assignable_role_ids`, `revocable`, and `usable`. The three
pages show to anyone who holds `user:manage` anywhere.
