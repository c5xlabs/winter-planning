# Wakes

What wakes a sentinel, who holds it, and how events are handed over. Paths are relative to Winter Fleet's
`src/winter_fleet/`.

## Queueing a wake

```python
# hub/domain/sentinels/wakes.py: engineering:wake-recorded
@dataclass(frozen=True)
class Cause:
    kind: WakeKind                     # the six events, "interval", or "by-hand"
    project_id: ProjectId | None
    subject: Subject | None            # the proposal, chunk, question, or gate
    step: StepKey | None               # the step that caused it, for the trace's link

class IWriteWakeRepository(Protocol):
    def queue(self, cause: Cause, *, at: datetime, transaction: LockedTransaction) -> int: ...    # at: the caller's instant
    # One insert-select: a wake for each live sentinel whose newest definition lists the kind and whose identity holds
    # fleet:view in the project (assume:wakes-within-reach), at the seat its lifetime scope names. Paused ones included.
```

| Kind                       | Written in the unit of                                                                                                                                                              | Subject      |
| -------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------ |
| `garden.proposal.raised`   | `write_delivery_plan` after `insert_delivered`, and `create_operator` after `.create`, which joins its unit                                                                         | Proposal     |
| `chunk.awaiting-promotion` | `insert_chunk_rows` when the same unit does not promote the chunk, and `record_demote_with_position`                                                                                | Chunk        |
| `chunk.escalated`          | `record_escalation`, and `record_bounce_escalation` when it answers `RECORDED`                                                                                                      | Chunk        |
| `question.asked`           | `record_question`                                                                                                                                                                   | Question     |
| `gate.opened`              | `record_decision`                                                                                                                                                                   | Gate         |
| `chunk.delivered`          | The write that first makes the chunk `done`, in `record_hub_step_transition`, `record_transition`, or `record_completion`, when it has a `delivery_repo_landed` row. Once per chunk | Chunk        |
| `interval`                 | The `sentinels` sweep                                                                                                                                                               | None         |
| `by-hand`                  | `POST /api/sentinels/{id}/wakes`                                                                                                                                                    | Any, or none |

A replayed fact that writes no row queues no wake. A wake is delivered even if its subject has since been settled; the
sentinel reads the subject's present state.

```python
# hub/domain/sentinels/sweep.py: SweepName.SENTINELS, every 15 s, one tenant or all
# 1. Intervals (decision:sentinel-agents/interval-wakes), per seat that could be woken: a project sentinel's in each
#    project its identity holds fleet:view in, or a tenant sentinel's one if it holds it in any:
#      due = the later of last_due and when this interval was defined, + every; due <= now
#      one is queued, unless an interval wake already waits there
#      last_due = the latest due moment not after now, so missed ones owe a single wake
# 2. Seats whose lease has expired: close the conversation as runner-lost (below).
```

## The lease

```python
# hub/domain/leases/: engineering:named-lease. Knows nothing of sentinels.
class INamedLeases(Protocol):
    def take(self, name: str, holder: str, ttl: timedelta, *, transaction) -> Held | None: ...   # None: someone holds it
    def renew(self, name: str, version: int, ttl: timedelta) -> datetime | Lost: ...
    def release(self, name: str, version: int, *, transaction) -> None: ...                      # a stale version: no-op
    def holds(self, name: str, version: int, *, transaction) -> bool: ...
    # One row per name under a keyed lock. version rises by 1 at each take, and at a break. Expiry is
    # expires_at <= IClock.now(), judged on every call; an expired holder has lost it, even if nobody else has taken it.
```

| Number                           | Value                                                                                             |
| -------------------------------- | ------------------------------------------------------------------------------------------------- |
| Lease life                       | 120 s from the last renewal (`decision:sentinel-agents/turn-timeout`)                             |
| Renewal                          | Every 20 s, on a task of its own, not the runner's 30 s tick                                      |
| The runner stops its own session | 100 s after it sent the last renewal that was answered                                            |
| Start limit                      | 5 minutes from launch to the model's first reply                                                  |
| Event time limit on the runner   | Counted from the first reply on its monotonic clock. The hub alone compares times with `limit_at` |
| Wait after a failed start        | 1 minute, doubling to 30, per runner and seat; cleared by a start                                 |

## The life of a wake

```mermaid
stateDiagram-v2
    [*] --> Queued
    Queued --> Offered: a runner takes the seat, or asks for the next
    Offered --> Queued: the model never replied
    Offered --> Started: the model's first reply, acknowledged by the hub
    Started --> Finished: the turn ended
    Started --> CutShort: time-limit, runner-lost, usage-limit, or removed
    Queued --> [*]: the sentinel is removed
```

```text
engineering:wake-queue
- A wake leaves the queue at Started and is never offered again.
- Until the hub has acknowledged Started, the conversation's credential is refused and the runner answers none of the
  session's `winter` calls. A wake offered twice can therefore have been read twice, and never acted on twice.
- Order within a seat is queued_at, then id. A wake back from Offered keeps its place.
```

## Runner and hub

All under `/api/fleet/sentinels`, with the runner's credential. Every call but the first carries the lease version; a
stale one answers `409 lease-lost`, and the runner stops the session. A conversation the runner never held answers
`404 conversation-not-found`, and a wake the conversation does not have in hand `409 wake-not-in-hand`. `started`,
`closed`, and `end` sent again for the same wake and version get the answer recorded the first time; a `notes_conflict`
commits nothing, so it is not recorded and the close is judged afresh. `invocations` and `turns` are the exceptions to
the version: the hub takes them by invocation id and by sequence number, from the runner that held the conversation, for
a day after it ends. So spending on an event cut short still counts, and no turn is lost to a slow hub.

```http
POST /take                       asked at each tick while the runner's gate admits a start
{"harnesses": […RunnerCapability], "counted_free": false}      # only harnesses that can be held to a sentinel's tools.
                                 # false: offer only seats whose entry does not count
200 {"conversation": SentinelConversation | null, "waiting": [{"sentinel", "project", "serves", "reason"}]}
                                 waiting: every seat with a wake queued that this answer did not offer, for the
                                 runner's page
                                 reason, the first that holds: paused, person-left, held, not-served, cannot-run,
                                 start-failed, agents-busy, runner-barred, or next: free, and the runner may ask again

POST /conversations/{id}/renewals                 {"version": 12}            -> {"expires_at": …}
POST /conversations/{id}/wakes/{wake}/started     {"version": 12, "session_id": …, "at": …} -> {"limit_at": …}
POST /conversations/{id}/turns                    {"version": 12, "from_seq": 40, "turns": […], "context_tokens": 62000} -> {"next_seq": 43}
POST /conversations/{id}/invocations              {"version": 12, "invocation_id": …, "wake_id": …, model, tokens, cost_usd, estimated_cost_usd}
POST /conversations/{id}/wakes/{wake}/closed      {"version": 12, "outcome": "finished", "notes_revision": 7}
     -> {"next": Wake} | {"notes_conflict": {"text": …, "revision": 8, "saved_text": …}} | {"stop": "queue-empty" | "paused" | "person-left" | "scope-changed" | "removed"}
POST /conversations/{id}/end                      {"version": 12, "cause": EndCause, "detail": …}   -> 204, lease released
```

```python
class SentinelConversation(WireModel):
    conversation_id: str                       # snc_<ulid>
    lease: {"version": int, "expires_at": str}
    sentinel: {"id": str, "name": str, "project": ProjectRef | None}
    session: NodeSessionConfig                 # the session_* fields of NodeConfig, defaults filled in
    instructions: str
    notes: {"text": str, "revision": int}
    wake: Wake                                 # {wake_id, kind, project?, subject?, summary, queued_at, queued_behind}
    event_time_limit_seconds: int
    hub_access: {"token": str, "tenant_id": str, "hub_url": str} | None

EndCause = "queue-empty" | "rotated" | "held-back" | "paused" | "person-left" | "time-limit" | "usage-limit"
         | "start-failed" | "runner-stopped" | "runner-lost" | "scope-changed" | "removed"
```

`take` chooses the seat whose oldest wake has waited longest, among those where all of these hold:

1. Its lease is free or expired, its sentinel is active, and it has a wake queued.
2. The runner serves it (`sentinels`, in [runner.md](./runner.md)) and is neither paused nor retired.
3. The runner's harnesses can run the session, by the rule that matches a graph's session to a runner's capabilities.
4. The runner is not waiting after a failed start there.
5. `StartCheck` admits the sentinel's person, read in the same unit (`product:access-model/checked-at-start`). A
   sentinel is new, so this always refuses, whatever `access.start_check` says.
6. No conversation is still open on a seat of the sentinel's former lifetime scope.

It picks a seat by reading, locks that seat's name, asks all six again under the lock, and on losing goes to the next
seat. It then takes the lease, closes what an expired holder left, writes the conversation, offers the wake, and settles
the event's grant. `closed` asks 1 and 5 again before it answers with `next`, and settles that event's grant afresh.

### The credential

```python
# engineering:sentinel-lease. Resolving the conversation's token: "wfw_" and 49 base62 characters, only its hash stored:
#   token -> conversation -> leases.holds(lease_name, version), a wake Started and not closed, now < limit_at + 60 s
#   otherwise 401 step-ended
Principal(user_id=<the sentinel's person>, via=<the wake in hand, with its Sentinel>, identity=<acts_as>,
          reach=<person's reach met with the identity's, as both stood when the event was offered>, hub_permissions=∅)
```

A `wfw_` token is resolved before `auth.mode` and the cookie are looked at, so a sentinel is never taken for the
operator. With no hub permission it passes no hub-level route, and it is admitted in its own tenant alone. `OwnGrant`
covers its identity, and a definition it changes is held to its own reach. It is the form `epic:agent-access` gives a
step's token, and whichever lands first builds what the two share.

`take` answers the token once, as `hub_access`; a runner launches nothing without one. Each offer settles the grant from
the sentinel's newest identity and its person. When that identity's area is no longer the one the conversation opened
with, the conversation is read as the whole tenant's from then on.

Each turn in `/turns` also carries its `wake_id` and `call_ids`. Places count from 0, and `next_seq` is the first with
no turn. The first turn sent for a place is kept, one over a cap keeps its place without its content, and a day after
the conversation ends the call answers 409 `turns-too-late`. Turns of a wake the conversation does not have answer 409
`wake-not-in-hand` and nothing sent with them is kept: a wake given back before it started is no longer the
conversation's, so the runner leaves its turns out. The hub replaces access keys (`wfk_`) and agent tokens (`wfw_`) in a
turn, and no other secret.

The hub judges `limit_at` and the lease itself, so a runner that fails to stop a session cannot keep its reach.

### Cut short

| What happened                                            | The wake                                                  | The conversation                                               | Next                                       |
| -------------------------------------------------------- | --------------------------------------------------------- | -------------------------------------------------------------- | ------------------------------------------ |
| `event_time_limit` passes                                | Closed, `time-limit`                                      | Ends; the runner stops the process group                       | A new conversation                         |
| The lease expires                                        | Closed, `runner-lost`, if Started; otherwise queued again | Ends, marked as possibly missing its last moments              | Any runner takes the seat                  |
| The runner stops or restarts                             | As above, reported by the runner when it can              | Ends, `runner-stopped`                                         | Any runner takes the seat                  |
| The subscription runs out mid-event                      | Closed, `usage-limit`                                     | Ends, and the runner's usage mark holds it back                | Another runner                             |
| The subscription runs out before the first reply         | Queued again                                              | Ends, `usage-limit`, and the runner's usage mark holds it back | Another runner                             |
| The session cannot start, or makes no reply in 5 minutes | Queued again                                              | Ends, `start-failed`, its detail on the sentinel's page        | Another runner, or this one after its wait |

### Notes

The sentinel writes its notes with `winter hub sentinel notes set`, at most 16 KiB; longer is refused with the size.
They are held on the wake and become the seat's notes when it closes `finished`, so an event cut short leaves those of
the event before. `closed` carries the revision of the seat's notes that the runner last received. If the sentinel saved
notes and an operator has corrected the seat's since that revision, it answers `notes_conflict`, with the operator's
text, its revision, and what the sentinel saved, and commits nothing. The runner sends both texts to the same
conversation, whose model saves the notes again.

After that turn the runner closes once more with the old revision, to learn what now stands. If the saved text changed
and the operator's did not, it closes with the new revision, and the merged text is kept. If the model saved nothing
new, the operator corrected the notes again, or no reply came within the event's limit, it closes with
`"notes_revision": null`, which keeps the operator's text.

### Spending

```python
def over_limit(s: Sentinel, now) -> bool:           # asked at each close; every seat of the sentinel together
    since = max(now - 24h, the last resume from a spend-limit pause)
    return s.spend_limit is not None and cost(invocations since `since`) >= s.spend_limit
```

Cost is counted as a chunk's cap counts it: what the harness billed, or else the estimate from its tokens and model.
Over the limit, `closed` writes `Paused("spend-limit")` with the amount and answers `stop: paused`; another seat's
running conversation finishes its event and stops the same way. Resuming starts the count again.

## Why a seat is waiting

Derived on read, the first that holds:

| Shown                                         | When                                                                 |
| --------------------------------------------- | -------------------------------------------------------------------- |
| Paused, by whom or by its limit               | `standing` is `Paused`                                               |
| Its person has left                           | `StartCheck` does not admit them                                     |
| No runner serves it                           | No registered runner's `sentinels` matches the seat                  |
| No runner serving it can run its session      | None of those has the harness and model                              |
| It could not start: the last detail           | Every one of those is waiting after a failed start                   |
| Held back: each runner, its lever, until when | Every one of those is paused, offline, at its agents, or `declining` |
