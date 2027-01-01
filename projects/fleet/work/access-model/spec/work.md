# Work and its person

Who work answers to, when it may start, and who did what to it. Paths are relative to Winter Fleet's
`src/winter_fleet/`.

## Domain

```python
# hub/domain/accountability/
class AccountableCause(StrEnum):
    INGESTED = "ingested"            # ingest, work item, routine run, accepted proposal
    PROMOTED = "promoted"
    GROUPED = "grouped"
    CADENCE = "cadence"
    CREATED = "created"              # a cadence, and later kinds of automation
    HANDED_OVER = "handed-over"
    CARRIED_OVER = "carried-over"

@dataclass(frozen=True)
class Accountable:                   # the newest fact per subject is in force
    subject: Subject                 # kind "chunk" | "cadence"; later epics add kinds
    user_id: UserId
    cause: AccountableCause
    set_at: datetime
```

| Write                                                                           | Person written, in the same transaction        |
| ------------------------------------------------------------------------------- | ---------------------------------------------- |
| Ingest, create a work item, run a routine                                       | The caller's `user_id`                         |
| Accept a proposal that mints a chunk                                            | The caller's `user_id`                         |
| Promote                                                                         | The caller's `user_id`, replacing the ingester |
| Cadence mints, with or without promoting                                        | The cadence's person                           |
| Group into a promoted chunk                                                     | The caller's `user_id`, on the survivor        |
| Group into a chunk not promoted                                                 | Nothing; the survivor keeps its person         |
| Create a cadence, by hand or from a file                                        | The caller's `user_id`                         |
| Edit, retire, or enable a cadence; demote, requeue, restart, or migrate a chunk | Nothing                                        |

`user_id` is always `Principal.user_id`, so whatever an agent starts answers to the agent's person. Under
`auth.mode = "none"` every read of an accountable person answers `operator`, whatever is stored.

## Starting a step

```python
class StartCheck:                                    # product:checked-at-start
    def judge(self, subject: Subject, *, transaction) -> Admitted | PersonLeft:
        # Reads the accountable person's membership and grants inside the caller's unit, never from a cache.
        # auth.mode = "none"                        -> Admitted(every verb)
        # the person has no membership in the tenant -> PersonLeft(user_id)
        # otherwise                                 -> Admitted(reach)   # engineering:start-time-grant
```

The check judges a start once. `step_starts` ([store.md](./store.md)) holds one row for each visit that has started.
While that row is live, `ended_at` null, the visit has started and nothing judges it again. It ends in the transaction
that moves the chunk off the node, releases its route, or restarts, stops, completes, or deletes it, and when it is
withdrawn (§Handing work over). An ended row counts as none. The store writes that end a visit end its row themselves,
and a census fails one that does not: a transition, a migration, a restart, and every write of `route_released`, which a
stop, a completion, a detach, a runner's retirement, a requeue, a landing, and a hub step each make. A detach during a
hub step ends its row like any release, and the step's next turn starts it again: below, a visit has had a turn while
its row is live. A gate, a node a person judges, is claimed by nobody and writes no row, and a decision a runner raises
within a step leaves the step's row live.

| Start                                                                                                        | Where the check runs                                                                        | `PersonLeft`                                                                                                                                                                                                                                                                                                                                                           |
| ------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| A runner's claim                                                                                             | `ClaimAdmission.node`, after the unmet-prerequisite rung                                    | `409 claim-dependency`, the refusal of a chunk that waits on another, with a detail that names the wait for a person. Every runner reads it as "not now"                                                                                                                                                                                                               |
| What a runner is offered                                                                                     | `peek_matched_queue`                                                                        | Skipped as a chunk the runner is not eligible for, not as a blocked one, which a runner that holds its place would wait at. The other two answers to "what is next", a runner's next claim and the legacy peek, skip it too. The claim still decides                                                                                                                   |
| The next runner step                                                                                         | `ApplyService._transition`, after the completion is accepted                                | The transition is recorded, and the chunk is let go or held (below)                                                                                                                                                                                                                                                                                                    |
| A runner step the hub moves a held chunk onto: after any hub step, a landing or a bounce alike, or a restart | The unit that writes the move                                                               | The move is recorded, and the chunk is let go or held (below)                                                                                                                                                                                                                                                                                                          |
| A step the hub runs                                                                                          | `FlowLineReconciler.submit`, and `_take_turn` under its lock when the visit has had no turn | No submission, or the turn is not taken. `FlowLine.eligible` is false for a submission whose visit has had no turn and whose person has left, so those behind it pass, and its place reads `passed-over`, the released state of one that may not pass, never `next`. The visit, not the submission, has had a turn: a submission that replaces another keeps its turns |
| A cadence's mint                                                                                             | `TenantCadence.due`, and again in the unit that mints                                       | Nothing is minted. The missed moments owe one run, as any missed schedule does                                                                                                                                                                                                                                                                                         |

The hub's requeue releases the route, so the claim that follows is judged; a runner's own requeue keeps its route and is
the same visit.

A step here is one visit to a node: its retries, nudges, checks, judge, resumed sessions, and a hub step's later polls
start no new one and are not checked.

| The chunk whose next step may not start                                           | What the hub does                                                                                                                                                                                                                                                                                                                                                   |
| --------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Neither the next step nor the last one a runner ran on this route is a shell step | Lets go: releases the route with cause `person-left` and answers `migrated`                                                                                                                                                                                                                                                                                         |
| Either is a shell step, whose working files would be lost                         | Holds: keeps the route and the environment, and answers `next` with no envelope, on which a runner keeps its binding. `GET /fleet/chunks/{id}/envelope` answers `409 person-left` while the visit has no live `step_starts` row and the check, set to enforce, still says `PersonLeft`; a missing row alone refuses nothing. The runner asks again at its next tick |

The flow driver's pass judges again each chunk that is held this way, and writes its start once someone has taken it
over or its person is back. A handover, and a membership that begins, wakes the driver. A completion replayed after
either answer gets that answer again, looked up before the route token is checked, as a replayed migration's is: the
`person-left` release holds the transition it followed in `route_released.reason`, which no view or live update shows as
a runner's reason. Letting a chunk go sends `queue-changed`, as any release that makes a chunk ready does.

```mermaid
sequenceDiagram
    participant R as Runner
    participant H as Hub
    R->>H: completion of build
    H->>H: one unit: record build → review, judge the start
    alt the person belongs to the tenant
        H-->>R: outcome next, next_envelope
    else the person has left
        H->>H: same unit: route_released, cause person-left
        H-->>R: outcome migrated, detail "waiting for someone to take it over"
        R->>R: releases the chunk's environments
        Note over H: The chunk is ready again at review, and no claim is admitted
        H->>H: handover
        R->>H: a claim starts review
    end
```

`migrated` is the outcome on which every supported runner already lets go of a chunk and waits to claim it afresh. When
the next step belongs to the hub or to a gate, the reply and the route are as today: the flow driver holds the hub's
step until the chunk is handed over, and a gate's answer arrives as a completion, which is checked like any other.

```toml
[access]
start_check = "log"   # "log" | "enforce"; read at each pass. engineering:start-check-warns-first
```

Under `log` a start that would be refused goes ahead and writes one `start-unattributed` event (warning) naming the
chunk, or for a mint the cadence, and why, at most once for each per day. The default is `log` in the release that ships
this epic and `enforce` in the next minor. It is a live setting: `winter hub admin settings set` turns it on and off,
and an edit to the file changes nothing once the hub holds a value for it. A start that finds none still takes the
file's.

A held chunk keeps its status. `ChunkDetail` and `ChunkSummary` carry a derived marker beside it, like `blocked`. Every
unfinished chunk whose person holds no membership carries it, never with sign-in off, when everything answers to
`operator` and nothing waits, under `log` too, where it shows what `enforce` would stop. `CadenceView` carries the same
marker for a cadence that is enabled, so an admin sees everything that waits (`product:checked-at-start`):

```python
class AwaitingPersonView(WireModel):
    since: str | None       # when the person's membership ended; null for `operator`, who never had one
    person: PersonRef | None    # in a detail only; null in ChunkSummary and in the cadence list, so no card names anyone
```

## Handing work over

```python
def hand_over(actor: Principal, from_: UserId, to: UserId) -> HandedOver:
    # user:manage at Tenant, and all of:
    #   so never a hub administrator who is no member: decision:access-model/outside-handover
    #   to is a member of the tenant, and is the actor or holds admin at Tenant
    #   actor.reach.includes(reach_of(to))             else 403 outranks-actor
    # Cadences first, so none mints for from_ meanwhile. One unit per 200 subjects, newest first: every chunk not done, stopped, or deleted, and every cadence not removed,
    # that answers to from_. Each unit takes the locks promotion and grouping take and reads each subject's person again
    # under them, so one promoted meanwhile keeps its new person. Writes one HANDED_OVER fact each. Running it again
    # finishes whatever a crash left.

def remove_member(actor: Principal, member: UserId, hand_to: UserId | None) -> Removed:
    # hand_to from an actor who may not hand over -> 403, and nobody is removed. Without it the work waits.
    # One identity unit: judge removal_refusal and the handover's rules; write the membership's end and a revocation of
    # every grant; end the person's keys and connections in this tenant (their own epics).
    # After it commits: hand_over, then end the person's event streams.
```

While the check enforces, removing a person also withdraws the start of a runner step in any of their chunks that is
paused and that no runner has reported a lease for, so resuming it starts nothing. A report that arrives later, of a
lease minted before the withdrawal, makes that start live again. A chunk running when its person is removed finishes its
step whatever the handover does: the next step's check reads whoever it answers to by then.

## Acts

Every act under a gate that changes something is one row, written in the transaction of the change it names
(`engineering:actors-by-user-id`). Later epics add a `via` kind each, and read the same rows.

```python
@dataclass(frozen=True)
class Act:
    act_id: str                      # act_<ulid>
    at: datetime
    kind: str                        # "<record>.<act>": chunk.requeue, cadence.edit, member.grant
    verb: Permission | None          # null: a member's own thing, under member()
    project_id: ProjectId | None     # null: the tenant's
    subject: Subject                 # the record changed, and its name as it was then
    chunk_id: ChunkId | None
    user_id: UserId | None           # or "operator"; null when a runner acted and named nobody
    identity: tuple[IdentityId, str] | None   # id, and its name as it was then
    via: ViaKind                     # "session" here
    via_id: str | None
    via_name: str | None
```

Services take the `Principal` and pass it to `IWriteActRepository.record(act, transaction=…)`; a census test fails a
mutating route under a gate or `member()` whose service records none. The hub's own routes, under `require_hub`, belong
to no tenant and record none. A request that changes nothing writes none: a pause of a paused chunk and a resume of a
running one are read under the chunk's lock and write neither a fact nor an act.

| Today                                                                   | Becomes                                                                                                                                                                                                                                                                                                                                                                                          |
| ----------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `set_by`, `stopped_by`, `requeued_by`, and their like hold a username   | They hold a user id. The hub resolves it wherever it leaves the hub: every view, the activity feed, the `by` of a live update, a refusal that says who acted first, and what a runner is sent, a worker's prompt included. A field that shows a username today shows the person's current username, so nobody's name changes on the page. A value that is no user's id is shown as it is written |
| A runner's own page pauses or resumes a chunk as the literal `operator` | The runner sends the signed-in person's id, as below. Until it does, the act is the runner's, with no person                                                                                                                                                                                                                                                                                     |
| `requeue.noted` from a runner names nobody                              | `RequeueNoted` gains `by_user_id`                                                                                                                                                                                                                                                                                                                                                                |
| `PauseReported.by` on a runner's own pause is whatever the client sent  | `PauseReported` gains `by_user_id`, the signed-in person's id, and `by` is then their username. With no signed-in person, as from the runner's own CLI, `by` is what the client sent, as today. The runner's floor clear, which it never reports to the hub, keeps the same pair in the runner's own store                                                                                       |

```http
POST /api/fleet/chunks/{chunk_id}/pause        # and /resume; runner credential
{"by_user_id": "usr_01J…"}                      # optional, so an older runner still works

202  the chunk
403  permission_required                        # that person does not hold chunk:control in the chunk's project now
```

The runner learns the id from the federation token's `sub` and keeps it in its session cookie; a session minted before
that carries none.

The hub judges the named person's current reach, not the runner's claim about it. With no `by_user_id` the act is
recorded as `via: runner` with the runner's id and no person.
