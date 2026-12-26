# Visibility

How a project's boundary is applied to reads (`engineering:area-in-the-store`). Paths are relative to Winter Fleet's
`src/winter_fleet/`.

## The narrowed store

```python
# hub/tenancy.py
@dataclass(frozen=True)
class StoreScope:
    tenant: TenantId
    projects: AllProjects | frozenset[ProjectId] = AllProjects()

# hub/store/schema.py: every tenant-owned table declares how a project is reached from it.
Table(..., info={"reach": "project"})   # its own project_id; a null one is the tenant's
Table(..., info={"reach": "chunk"})     # through chunk_id; a null one is the tenant's
Table(..., info={"reach": Parent("finding_id", findings)})  # through the row a column names, which may itself be
                                        # reached through a parent
Table(..., info={"reach": "linked"})    # work_sources, repositories, their lifecycle facts and former slugs, and flows
Table(..., info={"reach": "shared"})    # graphs and urgencies, with their children, and tenant_settings
Table(..., info={"reach": "tenant"})    # everything else
```

`ScopedStatements` adds the predicate to every table a `select`, `exists`, or `scope_join` names, beside `tenant_id`:

| `reach`   | Predicate when `projects` is a set                                                                        |
| --------- | --------------------------------------------------------------------------------------------------------- |
| `project` | `t.project_id IN (…)`                                                                                     |
| `chunk`   | `EXISTS (SELECT 1 FROM chunks c WHERE c.tenant_id = ? AND c.chunk_id = t.chunk_id AND c.project_id IN …)` |
| `Parent`  | `EXISTS` the row the column names, under that row's own predicate                                         |
| `linked`  | `EXISTS` a standing link from one of the projects                                                         |
| `shared`  | none                                                                                                      |
| `tenant`  | `FALSE`                                                                                                   |

This replaces `bzh:tenant-scoped-store`'s rule that a project is never part of a scope; the rule is amended with the
change.

The `Parent` tables hold neither a project nor a chunk: the facts of a finding, a scope, a routine, a cadence, and a
proposal; a cadence's chores and their scopes; a routine's scopes; answers and resolutions; a route's environments; a
close intent's attempts; a flow submission's children; and a transcript segment's derivations, which name their segment
without a foreign key. `tenant_settings` is `shared` because a routine's own view reads the default urgency; the
settings route is what takes the tenant-wide view.

With `AllProjects` nothing is added, so a tenant-wide member's reads keep today's statements and plans. An empty set
returns no rows. A dependency row is `chunk`-reached through both of its chunks, so a narrowed read never returns the id
of a hidden one.

The tenant schema gate fails a table with no `reach`, and one that declares `tenant` while a foreign key leads to a
project- or chunk-reached table, unless a list gives the reason. `TenantStatementGuard` also raises on a statement
issued on a narrowed scope that lacks the predicate its table declares. That guard runs in tests only, so
`ScopedConnections` itself raises `NarrowedWrite` when a narrowed scope is asked for a write.

Every hub adapter is one instance per tenant today, shared by every caller, and `TenantContainers` keeps one scope per
tenant id. A narrowed scope is therefore never given to it:

```python
# hub/scopes: a second family of read ports, opened for one request beneath the tenant's scope.
class NarrowedReads:
    def __init__(self, scope: StoreScope) -> None: ...    # the projects come from the gate, after it admits
    # Every read repository, read unit, and view assembler a route uses, each over ScopedConnections bound to this
    # scope. Its types are distinct from the tenant's, so a route cannot be handed the shared one by mistake.
```

It lives until the response has been sent, a streamed one included. The read services in `hub/domain` whose results a
route returns, such as `GardenRunService`, `CadenceReading`, `UrgencyReading`, and `LiveHolderReads`, belong to it too.

| Who holds it                                                           | Scope                                                    |
| ---------------------------------------------------------------------- | -------------------------------------------------------- |
| `NarrowedReads`: what a route returns                                  | Narrowed to `reach.where(<the gate's verb>)`             |
| `of_*` locators                                                        | Narrowed to every project the reach covers               |
| The member, role, identity, and invitation views                       | The tenant; each filters by area itself                  |
| Domain services, whose writes need the whole list, every edge, a count | The tenant, resolved as today and never handed to a view |
| `blocked_elsewhere`, and the order of the line waiting to land         | The tenant; the answer is filtered before it leaves      |
| Sweeps, the flow driver, and runner and host routes                    | The tenant, as today                                     |

A narrowed write raises `NarrowedWrite`. A domain refusal carries ids as fields, never inside its message, and the route
renders each through the narrowed reads: one it cannot read is written "a chunk in another project". That holds for the
chunk that already holds a work item, for the dependents that keep a chunk or an item from being deleted, and for a
dependency cycle. A refusal that lists projects or work sources lists the visible ones. Naming a hidden record in a path
or a body answers as naming one that does not exist, an unlink included. `?project=` stays a filter on top; a project
the caller cannot see answers as an unknown one.

## Surfaces

What a reach without the tenant-wide view gets, where the predicate alone does not settle it. A released field such a
reader may not see becomes null where it can be null today, and an empty string or an empty list where it cannot, so no
released client meets a shape it cannot read:

| Surface                        | Shown                                                                                                                                                                                                                                                                                                                                        |
| ------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Queue and backlog              | Visible chunks, `position` counted from the first of them. `next_cursor` is the last visible chunk's id, and the hub re-reads its rank; a cursor whose chunk has left the list starts from the top. A reorder's own answer is this same view                                                                                                 |
| Line waiting to land           | Flows of linked repositories. The line is judged over every submission, then filtered and renumbered, `arrival` included; a turn, verdict, landing, or record entry of a hidden chunk is omitted, not marked                                                                                                                                 |
| A chunk's wait on a hidden one | `blocked` counts and names visible prerequisites only, null when there are none; `blocked_elsewhere: true` stands for any hidden one                                                                                                                                                                                                         |
| A chunk's neighborhood         | Visible neighbours only                                                                                                                                                                                                                                                                                                                      |
| A chunk's runner               | The runner, workspace, environments, and host are hidden wherever a view carries them: the summary, `route` (null whole), usage, questions, decisions, requeue notes, runs, events, and the takeover command                                                                                                                                 |
| A chunk's other references     | `delete_refusal` and a work item's `web_url` name a hidden chunk as "a chunk in another project" or not at all                                                                                                                                                                                                                               |
| Work sources and repositories  | Those a visible project links, with their forge's and credential's id, slug, and name hidden                                                                                                                                                                                                                                                 |
| Events and activity            | Rows of visible chunks, open escalations included. Rows with no chunk go to tenant-wide viewers only, and so does a filter by runner                                                                                                                                                                                                         |
| A finding's absorber           | `superseded_by` is null when the finding that supersedes it is hidden                                                                                                                                                                                                                                                                        |
| Urgencies                      | `open_chunks` counts visible chunks                                                                                                                                                                                                                                                                                                          |
| Configuration export           | Visible projects and what they link, each routine's graph by name, and urgencies. For a caller without the tenant-wide view alone, `omitted` names the sections left empty: `forges`, `credentials`, `secrets`, and `settings`. It is a copy to read: applying refuses a document that carries `omitted`. Everyone else's export is as today |
| Configuration changes          | Rows with a visible `project_id`                                                                                                                                                                                                                                                                                                             |
| Analytics, spend, transcripts  | Projects where `transcript:read` is held, `fleet:view` for spend                                                                                                                                                                                                                                                                             |

## Live stream

```python
# foundation/events/broker.py. Routing stays on the hub; it is never sent.
@dataclass(frozen=True)
class Frame:
    seq: int
    cursor: str                                   # 16 random bytes, hex
    touches: TenantOnly | frozenset[ProjectId]
    event: HubEventType
    data: Payload

def deliver(sub: Subscriber, frame: Frame) -> bool:          # replay and live alike
    match sub.projects:                                      # reach.where(fleet:view), settled when it connects
        case AllProjects(): return True
        case shown: return frame.touches is not TenantOnly and bool(frame.touches & shown)
```

| Frame                                                       | `touches`                                                                                                                                       |
| ----------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| `chunk-changed`, `question-*`, `decision-*`, `flow-changed` | The chunk's project, read before the chunk is deleted. A change that meets or unmeets a dependency sends `chunk-changed` for each dependent too |
| `queue-changed`                                             | The project of every chunk whose place or list changed. Every publisher names them                                                              |
| `garden-changed`                                            | The project of the cadence, scope, routine, or proposal it names                                                                                |
| `event-logged`                                              | The chunk's project; `TenantOnly` for a row with no chunk                                                                                       |
| `runner-changed`, `host-changed`                            | `TenantOnly`                                                                                                                                    |

A frame that touches several projects reaches whoever sees any one of them. Where only someone who sees the whole of an
area may have a frame, as with a sentinel's, `epic:sentinel-agents` adds `AllOf(area)` as a further form of `touches`.

A narrowed subscriber's SSE `id` is the frame's `cursor`, so gaps in a count reveal nothing; a tenant-wide one keeps the
numeric id. `Last-Event-ID` accepts either from a tenant-wide subscriber. From a narrowed one a number is an id the ring
does not know, since how it was answered would tell how many events the tenant has. An id the ring does not know replays
what the ring holds, as today. A narrowed subscriber's payload also omits `runner_id`, `runner_name`, and `key`, whose
number counts every project's rows.

## Reordering within a project

```python
# product:reorder-within-project. QueueService.reorder and .place, under the list's QUEUE_RANKING lock.
def arrange(ranked: list[Ranked], act: Reorder | Place, may: AllProjects | frozenset[ProjectId]) -> list[Position]:
    if may is AllProjects:
        return today(ranked, act)
    moved = renormalized(ranked) if has_ties(ranked) else []   # new positions for all of them, in the same order
    ranked = with_positions(ranked, moved)
    own = [r for r in ranked if r.project_id in may]
    wanted = apply(act, own)                  # the same placement rules, over the actor's own chunks alone
    places = [r.position for r in own]        # the places those chunks already hold, in order
    return merged(moved, [Position(c, p) for c, p in zip(wanted, places) if c.position != p])   # the second wins
```

`may` is `reach.where(queue:reorder)`. A named or anchoring chunk that the caller can see and may not reorder answers
`403` naming `queue:reorder` and its project; one they cannot see answers today's `409 not_in_list`. The board therefore
anchors a move only on chunks its viewer may reorder: the nearest one above, else the nearest below.

Promoting and demoting follow the same rule (`decision:access-model/top-of-list`). The chunk joins the end of the list
it enters and is then placed by `arrange`, with `may` as `reach.where(chunk:control)`: `to_top` is the first place those
projects' chunks hold, and `after_chunk_id` the place after that chunk among them. An anchor the caller sees and does
not control answers `403` naming `chunk:control` and its project, and one they cannot see `409 not_in_list`. Held
tenant-wide, both act as today.
