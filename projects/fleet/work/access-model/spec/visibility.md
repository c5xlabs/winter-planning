# Visibility

How a project's boundary is applied to reads (`engineering:area-in-the-store`). Paths are relative to Blizzard's
`src/blizzard/`.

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
Table(..., info={"reach": "linked"})    # work_sources, repositories, and their lifecycle facts and former slugs
Table(..., info={"reach": "shared"})    # graphs and urgencies, with their children
Table(..., info={"reach": "tenant"})    # everything else
```

`ScopedStatements` adds the predicate to every table a `select`, `exists`, or `scope_join` names, beside `tenant_id`:

| `reach`   | Predicate when `projects` is a set                                                                        |
| --------- | --------------------------------------------------------------------------------------------------------- |
| `project` | `t.project_id IN (…)`                                                                                     |
| `chunk`   | `EXISTS (SELECT 1 FROM chunks c WHERE c.tenant_id = ? AND c.chunk_id = t.chunk_id AND c.project_id IN …)` |
| `linked`  | `EXISTS` a standing link from one of the projects                                                         |
| `shared`  | none                                                                                                      |
| `tenant`  | `FALSE`                                                                                                   |

This replaces `bzh:tenant-scoped-store`'s rule that a project is never part of a scope; the rule is amended with the
change.

With `AllProjects` nothing is added, so a tenant-wide member's reads keep today's statements and plans. An empty set
returns no rows. A dependency row is `chunk`-reached through its dependent.

The tenant schema gate fails a table with no `reach`. `TenantStatementGuard` also raises on a statement issued on a
narrowed scope that lacks the predicate its table declares.

| Who holds it                                                           | Scope                                                    |
| ---------------------------------------------------------------------- | -------------------------------------------------------- |
| Read repositories injected into a route, and the views it assembles    | Narrowed to `reach.where(<the gate's verb>)`             |
| `of_*` locators                                                        | Narrowed to every project the reach covers               |
| The member, role, identity, and invitation views                       | The tenant; each filters by area itself                  |
| Domain services, whose writes need the whole list, every edge, a count | The tenant, resolved as today and never handed to a view |
| Sweeps, the flow driver, and runner and host routes                    | The tenant, as today                                     |

A narrowed write raises `NarrowedWrite`. A domain refusal carries ids, and the route renders each through the narrowed
reads: one it cannot read is written "a chunk in another project". `?project=` stays a filter on top; a project the
caller cannot see answers as an unknown one.

## Surfaces

What a reach without the tenant-wide view gets, where the predicate alone does not settle it:

| Surface                        | Shown                                                                                                                                       |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------- |
| Queue and backlog              | Visible chunks, `position` counted from the first of them. `next_cursor` is the last visible chunk's id, and the hub re-reads its rank      |
| Line waiting to land           | Flows of linked repositories. Submissions renumbered among the visible; a turn held by a hidden chunk is omitted, not marked                |
| A chunk's wait on a hidden one | `blocked` counts and names visible prerequisites only, null when there are none; `blocked_elsewhere: true` stands for any hidden one        |
| A chunk's neighborhood         | Visible neighbours only                                                                                                                     |
| A chunk's runner               | `runner_id`, `runner_name`, `workspace_id`, and the host are null, wherever a chunk view carries them                                       |
| Events and activity            | Rows of visible chunks. Rows with no chunk go to tenant-wide viewers only                                                                   |
| Urgencies                      | `open_chunks` counts visible chunks                                                                                                         |
| Configuration export           | Visible projects and what they link, graphs' names, and urgencies. `forges`, `credentials`, `secrets`, and `settings` are absent, not empty |
| Configuration changes          | Rows with a visible `project_id`                                                                                                            |
| Analytics, spend, transcripts  | Projects where `transcript:read` is held, `fleet:view` for spend                                                                            |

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
| `queue-changed`                                             | The project of every chunk whose place or list changed                                                                                          |
| `event-logged`                                              | The chunk's project; `TenantOnly` for a row with no chunk                                                                                       |
| `runner-changed`, `host-changed`                            | `TenantOnly`                                                                                                                                    |

A narrowed subscriber's SSE `id` is the frame's `cursor`, so gaps in a count reveal nothing; a tenant-wide one keeps the
numeric id. `Last-Event-ID` accepts either. An id the ring no longer holds starts at the newest frame, as today.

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
`403` naming `queue:reorder` and its project; one they cannot see answers today's `409 not_in_list`.
