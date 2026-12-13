# Inspect work and order both queues

## Interfaces

`product:queue-parity`. Use `--hub-url URL`, then `BZ_HUB_URL`, then `http://127.0.0.1:8421`. Send the saved bearer for
that URL only. Where listed, `--tenant TENANT_ID` overrides `BZ_HUB_TENANT` and sets `X-Blizzard-Tenant`. With no
selector the Hub must resolve a single membership. Text is the default. `--json` returns the response body unless a
command specifies a projection or document format. Warnings go to stderr.

Brackets mark optional inputs. `...` repeats a value or option. Exit 0 on success, 2 for invalid usage and 1 for an
operational failure unless noted.

Example:

```sh
winter hub queue move "$CHUNK" --gap "$LEFT" "$RIGHT" --tenant "$TENANT" --json
```

### `winter hub status`

Show chunks and their derived state, registered runners, open questions and spend since 1970-01-01 UTC. A project filter
narrows the chunks, questions and spend, not the runner registry.

```text
winter hub status [--project PROJECT] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--project`: Show only this project's chunks, their open questions and its spend, by id or slug; the runners are the
  whole fleet. Without it, every project of the tenant is shown.

**HTTP:** `GET /api/chunks` → `GET /api/runners` → `GET /api/questions` → `GET /api/spend`.

**Result:** Apply `project` to all but runners. Always send `since=1970-01-01T00:00:00+00:00` for spend. `--json`
returns `chunks` (array across all pages), `runners` (the entire registry object including its `runners` array),
`questions` (array) and `spend` (object). Text prints counts and rows in that order, then all-time cost.

### `winter hub queue get`

Show the whole ready queue, front first.

```text
winter hub queue get [--project PROJECT] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--project`: Show only this project's records, by id or slug. Without it, every project of the tenant is shown.

Hidden aliases: `show` and `read` in place of `get`.

**HTTP:** `GET /api/queue`. Success: 200 · object with `entries`, `next_cursor`.

**Result:** Collect all pages. JSON is `{"entries":[...]}` in whole-list order.

### `winter hub queue move`

Move CHUNK_ID to the place one form names in the ready queue, whole list counted. Name exactly one: --front, --after,
--before, --between or --gap, or the deprecated POSITION (0 is the front). No other chunk changes place. Refused when
CHUNK_ID or a chunk it is placed against is not ready, a backlog chunk included.

```text
winter hub queue move CHUNK_ID [POSITION] [--front] [--after CHUNK] [--before CHUNK] \
  [--between AFTER BEFORE] [--gap LEFT RIGHT] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `POSITION`: Integer. Zero-based whole-list index. Deprecated; use a placement option.
- `--front`: Place CHUNK_ID at the front.
- `--after`: Place CHUNK_ID right after CHUNK.
- `--before`: Place CHUNK_ID right before CHUNK.
- `--between`: Place CHUNK_ID somewhere between AFTER and BEFORE, which need not be neighbours. Refused when BEFORE
  stands ahead of AFTER.
- `--gap`: Place CHUNK_ID between the neighbours LEFT and RIGHT, '-' for the front or the end. Refused, with nothing
  moved, when they are no longer neighbours.

**HTTP:** `POST /api/queue/placement` or `POST /api/queue/position`.

**Result:** Choose exactly one placement. Resolve numeric POSITION against the complete unfiltered list with the moving
ID removed, clamp to its bounds and send `after_chunk_id` or null to `/position`. Send named forms as `chunk_id` plus
`placement` to `/placement`. Never substitute another neighbor after a conflict.

### `winter hub queue set`

Replace the whole ready-queue order with CHUNK_IDS, front to back. Ready chunks not named keep their relative order
after the named ones. Refused when an id is not ready (a backlog chunk included) or repeats.

```text
winter hub queue set CHUNK_ID... [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `CHUNK_ID`: One or more, in order.

**HTTP:** `PUT /api/queue`. Success: 200 · object with `entries`.

**Result:** Send `chunk_ids` in the given order in one request. Do not issue a series of moves.

### `winter hub backlog get`

Show the whole backlog, front first, at its whole-list positions.

```text
winter hub backlog get [--project PROJECT] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--project`: Show only this project's records, by id or slug. Without it, every project of the tenant is shown.

Hidden aliases: `show` and `read` in place of `get`.

**HTTP:** `GET /api/backlog`. Success: 200 · object with `entries`, `next_cursor`.

**Result:** Collect all pages. JSON is `{"entries":[...]}` in whole-list order.

### `winter hub backlog move`

Move CHUNK_ID to the place one form names in the backlog, whole list counted. Name exactly one: --front, --after,
--before, --between or --gap, or the deprecated POSITION (0 is the front). No other chunk changes place. Refused when
CHUNK_ID or a chunk it is placed against is not in the backlog, a ready chunk included.

```text
winter hub backlog move CHUNK_ID [POSITION] [--front] [--after CHUNK] [--before CHUNK] \
  [--between AFTER BEFORE] [--gap LEFT RIGHT] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `POSITION`: Integer. Zero-based whole-list index. Deprecated; use a placement option.
- `--front`: Place CHUNK_ID at the front.
- `--after`: Place CHUNK_ID right after CHUNK.
- `--before`: Place CHUNK_ID right before CHUNK.
- `--between`: Place CHUNK_ID somewhere between AFTER and BEFORE, which need not be neighbours. Refused when BEFORE
  stands ahead of AFTER.
- `--gap`: Place CHUNK_ID between the neighbours LEFT and RIGHT, '-' for the front or the end. Refused, with nothing
  moved, when they are no longer neighbours.

**HTTP:** `POST /api/backlog/placement` or `POST /api/backlog/position`.

**Result:** Choose exactly one placement. Resolve numeric POSITION against the complete unfiltered list with the moving
ID removed, clamp to its bounds and send `after_chunk_id` or null to `/position`. Send named forms as `chunk_id` plus
`placement` to `/placement`. Never substitute another neighbor after a conflict.

### `winter hub backlog set`

Replace the whole backlog order with CHUNK_IDS, front to back. Backlog chunks not named keep their relative order after
the named ones. Refused when an id is not in the backlog (a ready chunk included) or repeats.

```text
winter hub backlog set CHUNK_ID... [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `CHUNK_ID`: One or more, in order.

**HTTP:** `PUT /api/backlog`. Success: 200 · object with `entries`.

**Result:** Send `chunk_ids` in the given order in one request. Do not issue a series of moves.

### `winter hub chunk get`

Show one chunk: status, current node, holding runner, pointers, dependencies, and cost.

```text
winter hub chunk get CHUNK_ID [--json] [--tenant TENANT_ID] [--hub-url URL]
```

Hidden aliases: `show` and `read` in place of `get`.

**HTTP:** `GET /api/chunks/{chunk_id}`. Success: 200 · object including `chunk_id`, `current_node_id`, `graph_id`,
`project_id`, `status`, `work_refs`, `artifacts`, `awaiting_external_merge`, `blocked`.

### `winter hub chunk list`

List chunks with each one's status.

```text
winter hub chunk list [--project PROJECT] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--project`: Show only this project's records, by id or slug. Without it, every project of the tenant is shown.

**HTTP:** `GET /api/chunks`. Success: 200 · object with `board_done_policy`, `chunks`, `next_cursor`.

**Result:** `--json` emits the ordered array of records directly, without a page wrapper.

### `winter hub chunk work-items`

Show CHUNK's work items as their sources report them, one entry per pointer. An item its source fails to fetch shows
that error in its own entry; the rest still list.

```text
winter hub chunk work-items CHUNK_ID [--json] [--tenant TENANT_ID] [--hub-url URL]
```

**HTTP:** `GET /api/chunks/{chunk_id}/work-items`. Success: 200 · object with `items`.

### `winter hub chunk pm`

Hidden deprecated alias for `winter hub chunk work-items`. Warn on stderr even in JSON mode.

```text
winter hub chunk pm CHUNK_ID [--json] [--tenant TENANT_ID] [--hub-url URL]
```

**HTTP:** `GET /api/chunks/{chunk_id}/work-items`. Success: 200 · object with `items`.

### `winter hub flow get`

Show one flow: its open turn, the chunks in line with their place, and its last verdict and landing. With --record, the
flow's record instead — every submission, turn, landing and withdrawal, newest first, up to --limit entries.

```text
winter hub flow get FLOW_ID [--record] [--limit N] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--record`: Print the flow's record, newest first, instead.
- `--limit`: With --record, the most entries to print. Integer, `N>=1`. Default: `50`.

Hidden aliases: `show` and `read` in place of `get`.

**HTTP:** `GET /api/flows/{flow_id}` or `GET /api/flows/{flow_id}/record`.

**Result:** Without `--record`, ignore `--limit`. Otherwise request `limit=min(200,remaining)`, following `next_before`
as `before` until null or the requested count. Emit `{"facts":[...],"next_before":...}` newest first.

### `winter hub flow list`

List the tenant's flows: each branch's open turn, the chunks in line with their place, and its last verdict and landing.
Shows only flows with a chunk in line or a change in the last 48 hours unless --all.

```text
winter hub flow list [--all] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--all`: Every flow, not only those with a chunk in line or a change in the last 48 hours.

**HTTP:** `GET /api/flows`. Success: 200 · object with `flows`.

## Flows

`flow list` sends `active=true` unless `--all` omits it. Retain the `flows` wrapper. For chunk work items retain the
`items` wrapper; text prints each pointer label with title, `(no title)` or its own error. Prefer `label`, then
`slug#ref`, then `source#ref`.

Queue and backlog text rows use `POSITION  ID  urgency=SLUG  graph=GRAPH_ID`. Chunk list rows use ID, status (width 16),
urgency (width 12), `@ NODE` and cost (right-aligned width 10); prefer node name then ID. Status uses node ID and omits
urgency. Use `-` for absent node or urgency and append `[blocked on ID]` for blocked work. Show cost plus any estimate
as `$0.00`, prefix `~` for a non-null estimate including zero and suffix `+` for partial.

Both move endpoints send `chunk_id`. Warn on stderr for deprecated numeric positions. Return the full order in JSON;
text reports `moved ID to position N`. Named placement reads no list before POST and appends
`(after LEFT, before RIGHT)` using `at the front` or `at the end` for missing neighbors. A failed named move reports the
refusal once with the required placement endpoint, including for an untyped 405; never retry as numeric. Empty queue and
backlog reads identify the empty list in text.

For complete queue, backlog and chunk lists, request `limit=1000`; append rows in server order and pass each
`next_cursor` back as `cursor` until null. Discard incomplete aggregates on error. Filtered positions are never
renumbered. For placement send `kind: front`, `kind: after` or `before` with `anchor_chunk_id`, or `kind: between` or
`gap` with `after_chunk_id` and `before_chunk_id`. Map a `-` gap boundary to null.
