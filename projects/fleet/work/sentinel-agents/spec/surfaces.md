# Surfaces

Routes, commands, pages, and the hub's tables. Gates are in [definition.md](./definition.md).

## HTTP

All under `/api/sentinels`. `{id}` is a sentinel's id or name.

| Method and path                                  | Body or query → answer                                                                                                                                                                                                                                                                                                                                                   |
| ------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `GET /`                                          | → `[SentinelView]`                                                                                                                                                                                                                                                                                                                                                       |
| `PUT /`                                          | A definition, as YAML or JSON, instructions inlined. Creates it, or updates the one of that name → `{outcome: "created" \| "updated" \| "unchanged", sentinel}`; `?dry_run=true` writes nothing, answers a null `sentinel` when it would create one, and adds `runners: [{name, serves, reason?}]` and `acts_with: ReachView`; 422 `definition-faults [{path, message}]` |
| `GET /{id}`, `GET /{id}/definition`              | → `SentinelView`, a removed one by its id alone; → the YAML, with the version as its `ETag`                                                                                                                                                                                                                                                                              |
| `PUT /{id}/definition`, `If-Match`               | The board's save, rename included → the same answers; 409 `revision-conflict`                                                                                                                                                                                                                                                                                            |
| `DELETE /{id}`                                   | → 204                                                                                                                                                                                                                                                                                                                                                                    |
| `POST /{id}/pause`, `POST /{id}/resume`          | → `SentinelView`                                                                                                                                                                                                                                                                                                                                                         |
| `POST /{id}/wakes`                               | `{project?, again?: wake_id}` → the wake. A project sentinel needs `project` or `again`, which takes that wake's subject and project                                                                                                                                                                                                                                     |
| `GET`, `PUT /{id}/notes?project=`                | `{text, revision}`, at most 16 KiB. From the sentinel itself, `PUT` writes the wake's `pending_notes` instead, and `GET` gives those back. An operator's `PUT` answers 409 `notes-revision-conflict` with the text as it stands, left out for one who may not read it                                                                                                    |
| `GET /{id}/conversations?project=&q=&cursor=`    | → `[ConversationView]`, newest first; `q` searches their turns' text                                                                                                                                                                                                                                                                                                     |
| `GET /conversations/{conversation_id}?from_seq=` | → `{conversation, turns, next_seq}`; `next_seq` is null at the last turn                                                                                                                                                                                                                                                                                                 |
| `GET /reports?sentinel=&project=&about=&cursor=` | → `[ReportView]`, newest first                                                                                                                                                                                                                                                                                                                                           |
| `POST /reports`                                  | `{text, about?: {kind: "chunk" \| "proposal", id}}`, at most 8 KiB. Accepted from a sentinel's own credential only                                                                                                                                                                                                                                                       |

```python
class SentinelView(WireModel):
    sentinel_id: str; name: str; lifetime_scope: Literal["tenant", "project"]
    acts_as: IdentityRef; person: PersonRef
    wake: list[str]; standing: StandingView
    spent_last_day_usd: float; spend_limit_usd: float | None
    editable: bool; removed_at: str | None
    seats: list[SeatView]              # a project sentinel's: the projects it has been woken in

class SeatView(WireModel):
    project: ProjectRef | None
    state: Literal["asleep", "working", "waiting", "paused"] | Unrecognized
    waiting_because: WaitingView | None    # {reason, detail, runners: [{name, lever, detail, until}]}
    working_on: WakeView | None; runner: RunnerRef | None
    last_woke: WakeView | None; next_interval_at: str | None
    queue: list[WakeView]                  # the first 20, with queued: int for them all

class ConversationView(WireModel):
    conversation_id: str; project: ProjectRef | None; definition_version: int
    opened_at: str; ended_at: str | None; end_cause: str | None
    maybe_incomplete: bool                 # its runner was lost
    wakes: list[WakeView]                  # each: kind, subject, outcome, acts [ActView], cost_usd
    compacted_at: list[str]                # the times of turns marked `compaction` (below)
    turns: int; context_tokens: int | None
    runner: RunnerRef | None               # null without fleet:view across the tenant
```

A compaction is marked beside the turn and never as a new kind of turn, since `TurnKind` is closed to the clients of
supported releases. `NormalizedTurn` gains `compaction: bool = False`, which each harness's normalizer sets on the turn
that holds the summary, and `/turns` carries it as an optional field. Chunk transcripts ship as they do today.

A sentinel reads its own seat's conversations, within its identity's present area, and its notes whatever its role
holds. Every turn of a conversation is served with the call ids it made, and an act with a `call_id` links to the turn
that holds it: `turn_seq`, null until that turn arrives. An act has `via: "sentinel"`, the wake's id, the
`conversation_id`, and the sentinel's name. Saving or correcting notes and sending a report are acts; `GET /api/events`
gains `actor=sentinel:sen_…`, its `agents` includes these acts, and its actors list the sentinels.

A chunk's detail and a proposal's gain `reports`, those the reader may see.

```text
SSE   sentinel-changed {sentinel_id, project_id?}              standing, queue, wake, conversation, or report
      sentinel-turns   {conversation_id, from_seq, next_seq}   the page then reads the turns
      Frame.touches gains the form AllOf(area), beside a set of projects, which reaches whoever sees any one: sent only to a
      subscriber who sees all of it. sentinel-changed: the identity's area. sentinel-turns: the conversation's
```

## CLI

```text
winter hub sentinel list
winter hub sentinel show NAME [--project P]
winter hub sentinel apply FILE [--dry-run]          # `-` reads stdin, with the instructions inline
winter hub sentinel get NAME --yaml
winter hub sentinel pause | resume | delete NAME
winter hub sentinel wake NAME [--project P] [--again WAKE]
winter hub sentinel notes get | set [NAME] [--project P]        # set reads stdin. Inside a sentinel, NAME is its own
winter hub sentinel conversation list [NAME] [--project P] [--search TEXT]   # inside a sentinel, NAME is its own
winter hub sentinel conversation show CONVERSATION [--follow]
winter hub sentinel report [--about chunk:ID | proposal:ID]     # inside a sentinel only; reads stdin
winter hub sentinel reports [--sentinel NAME] [--project P]
```

## Board and runner page

| Route                                  | Holds                                                                                                                                                                                                                                                                                                                                       |
| -------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `sentinels`                            | The list and the open one ([mockup](../mockups/hub.html)): seats, queue, notes, the running conversation turn by turn, and those before it with where each rotated or compacted                                                                                                                                                             |
| `sentinels/new`, `sentinels/{id}/edit` | Form ([mockup](../mockups/hub-setup.html)) and file ([mockup](../mockups/hub-setup-file.html)), two views of one draft: switching renders or parses it, and a faulty file stays in the file view                                                                                                                                            |
| `sentinels/reports`                    | The feed ([mockup](../mockups/hub-reports.html))                                                                                                                                                                                                                                                                                            |
| The runner's `sentinels` page          | What each runner serves, what it is running, and what it ran ([mockup](../mockups/runner.html)), read from the runner's own store, the last answer to `take`, and its transcript source through `GET /api/sentinels` and `GET /api/sentinels/conversations/{id}` there. Its turns show only to someone whose `verbs` hold `transcript:read` |

The form's identities are `GET /api/identities` where `usable`. Its "Runners" and "What this will do" panels come from
the dry run, which also answers the runners that could serve the definition and what its identity may do.

## Data

Every table is the tenant's. `seat` stands for `sentinel_id` and a null or set `project_id`; each uniqueness per seat is
two partial indexes, one where `project_id` is null.

| Table                     | Columns                                                                                                                                                                                                                                                                                                                                                                                                              | Keys and indexes                                                                                                                                                                                                     |
| ------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `sentinels`               | `sentinel_id`, `name`, `created_at`, `removed_at` null                                                                                                                                                                                                                                                                                                                                                               | Unique `(tenant_id, name)` where live                                                                                                                                                                                |
| `sentinel_definitions`    | `sentinel_id`, `version`, `document` JSON as text, `lifetime_scope`, `identity_id`, `set_at`, `set_by`                                                                                                                                                                                                                                                                                                               | PK `(sentinel_id, version)`; `(tenant_id, sentinel_id, version)`; `(tenant_id, identity_id)`                                                                                                                         |
| `sentinel_wake_kinds`     | `sentinel_id`, `kind`, `every_minutes` null, `defined_at`: the newest version's                                                                                                                                                                                                                                                                                                                                      | PK `(sentinel_id, kind)`; `(tenant_id, kind)`                                                                                                                                                                        |
| `sentinel_standing_facts` | `sentinel_id`, `paused`, `cause`, `detail` null, `set_at`, `set_by`                                                                                                                                                                                                                                                                                                                                                  | `(tenant_id, sentinel_id, id)`                                                                                                                                                                                       |
| `sentinel_wakes`          | `wake_id`, seat, `kind`, `event_project_id` null, `subject_kind` null, `subject_id` null, `cause_chunk_id` null, `cause_epoch` null, `queued_at`, `conversation_id` null, `offered_at`, `started_at`, `limit_at`, `closed_at`, `outcome`, `close_answer` JSON (what the close was answered, for one sent again), `pending_notes`, `reach` JSON with its `grant_user_id` and `grant_identity_id`, all null until then | `(tenant_id, sentinel_id, project_id, queued_at, wake_id)` where not started; `(tenant_id, sentinel_id, project_id)`; at most one queued `interval` per seat; `(closed_at, wake_id)`; `(tenant_id, conversation_id)` |
| `sentinel_intervals`      | seat, `last_due`                                                                                                                                                                                                                                                                                                                                                                                                     | Unique per seat                                                                                                                                                                                                      |
| `sentinel_conversations`  | `conversation_id`, seat, `definition_version`, `area_project_id` null, `runner_id`, `lease_version`, `token_hash`, `opened_at`, `ended_at` null, `end_cause` null, `detail` null, `context_tokens` null                                                                                                                                                                                                              | Unique `token_hash` hub-wide; `(tenant_id, sentinel_id, project_id, opened_at)`; at most one with no `ended_at` per seat                                                                                             |
| `sentinel_turns`          | `conversation_id`, `seq`, `wake_id`, `runner_id`, `turn` JSON (null over a cap), `search_text`, `call_ids` JSON, `byte_count`, `received_at`                                                                                                                                                                                                                                                                         | PK `(conversation_id, seq)`; `(tenant_id, conversation_id, seq)`; `(tenant_id, runner_id, received_at)`                                                                                                              |
| `sentinel_invocations`    | `invocation_id`, `conversation_id`, `wake_id`, `runner_id`, `model`, the token counts, `cost_usd` null, `estimated_cost_usd` null, `ended_at`                                                                                                                                                                                                                                                                        | PK `invocation_id`; `(tenant_id, conversation_id)`                                                                                                                                                                   |
| `sentinel_notes`          | seat, `text`, `revision`, `area_project_id` null, `set_at`, `set_by` null, `wake_id` null                                                                                                                                                                                                                                                                                                                            | Append-only; the newest per seat is in force                                                                                                                                                                         |
| `sentinel_reports`        | `report_id`, `sentinel_id`, `conversation_id`, `wake_id`, `project_id` null, `about_kind` null, `about_id` null, `text`, `at`                                                                                                                                                                                                                                                                                        | `(tenant_id, at, report_id)`, `(tenant_id, about_kind, about_id)`                                                                                                                                                    |
| `sentinel_start_failures` | `runner_id`, seat, `failures`, `detail`, `retry_at`                                                                                                                                                                                                                                                                                                                                                                  | One per runner and seat; deleted by a start                                                                                                                                                                          |
| `named_leases`            | `name`, `holder` null, `version`, `expires_at` null                                                                                                                                                                                                                                                                                                                                                                  | PK `(tenant_id, name)`                                                                                                                                                                                               |
| `wake_trace_cursor`       | As `trace_cursor`                                                                                                                                                                                                                                                                                                                                                                                                    | Global                                                                                                                                                                                                               |
| `acts`                    | gains `sentinel_id` null, `conversation_id` null, `call_id` null                                                                                                                                                                                                                                                                                                                                                     | `(tenant_id, call_id)`, `(tenant_id, sentinel_id, at, act_id)`                                                                                                                                                       |

The hub's revisions form one line, so no two of these are built at once. They land in the order of the slices that add
them.

These are `reach: tenant` to the store; the routes apply the identity's area themselves. `sentinel_turns` takes the
per-record and per-runner caps of `transcript_segments`, each counted over its own rows.
