# Diagnose activity and recover exports

## Interfaces

`product:diagnostics-parity`. Use `--hub-url URL`, then `BZ_HUB_URL`, then `http://127.0.0.1:8421`. Send the saved
bearer for that URL only. Where listed, `--tenant TENANT_ID` overrides `BZ_HUB_TENANT` and sets `X-Blizzard-Tenant`.
With no selector the Hub must resolve a single membership. Text is the default. `--json` returns the response body
unless a command specifies a projection or document format. Warnings go to stderr.

Brackets mark optional inputs. `...` repeats a value or option. Exit 0 on success, 2 for invalid usage and 1 for an
operational failure unless noted.

Example:

```sh
winter hub events --severity warning --project "$PROJECT" --limit 20 --json
```

### `winter hub events`

Read the operational event feed — the event log unified with open escalations, newest first. `--json` prints the
response, `detail` included.

```text
winter hub events [--severity VALUE] [--runner RUNNER] [--chunk CHUNK] [--since TIME] [--limit N] \
  [--project PROJECT] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--severity`: Only this severity. Choose one of `critical`, `warning`, `info`.
- `--runner`: Only events from this runner.
- `--chunk`: Only events about this chunk.
- `--since`: Only records at/after this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.
- `--limit`: Max rows (1-200, default 200). Integer, `1<=N<=200`.
- `--project`: Show only this project's records, by id or slug. Without it, every project of the tenant is shown.

**HTTP:** `GET /api/events`. Success: 200 · object with `events`.

### `winter hub analytics events`

List the transcript events matching the given filters: one page by default, or every match streamed as NDJSON to stdout
under `--ndjson`.

```text
winter hub analytics events [--graph GRAPH] [--source SOURCE] [--since TIME] [--until TIME] \
  [--extractor-version EXTRACTOR_VERSION] [--kind KIND] [--tool TOOL] [--subject-prefix SUBJECT_PREFIX] \
  [--node NODE] [--harness-id HARNESS_ID] [--harness-version HARNESS_VERSION] [--model MODEL] \
  [--effort EFFORT] [--project PROJECT] [--cursor CURSOR] [--limit N] [--ndjson] [--json] \
  [--tenant TENANT_ID] [--hub-url URL]
```

- `--graph`: Scope to one workflow graph.
- `--source`: Scope to one work source, by id or slug, or hub.
- `--since`: Only records at/after this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.
- `--until`: Only records before this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.
- `--extractor-version`: The event-extraction version to read (defaults to the current version).
- `--kind`: Narrow to one event kind.
- `--tool`: Narrow to one tool name.
- `--subject-prefix`: Narrow to subjects with this prefix.
- `--node`: Narrow to one node id.
- `--harness-id`: Narrow to one harness family.
- `--harness-version`: Narrow to one harness version.
- `--model`: Narrow to one model.
- `--effort`: Narrow to one effort level.
- `--project`: Show only this project's records, by id or slug. Without it, every project of the tenant is shown.
- `--cursor`: Resume from a prior page's next_cursor; one call reads one page.
- `--limit`: Max rows in one page (1-1000, default 200). Illegal with --ndjson. Integer.
- `--ndjson`: Stream every matching event as NDJSON to stdout, unpaged. Incompatible with --json/--cursor/--limit.

**HTTP:** `GET /api/analytics/events` or `GET /api/analytics/events/ndjson`.

Read one page of 200 events unless `--limit` overrides the size. Pass `--cursor` to resume. In stream mode reject
`--json`, `--cursor` and `--limit` before connecting; write each returned NDJSON record directly.

### `winter hub analytics re-derive`

Re-derive transcript analytics now for one segment, one chunk, or every candidate (neither option given), while the hub
keeps serving. Prints how many segments were derived and how many remain; when some remain, running it again continues.
A segment that is not visible derives nothing.

```text
winter hub analytics re-derive [--segment SEGMENT] [--chunk CHUNK] [--limit N] [--json] [--tenant TENANT_ID] \
  [--hub-url URL]
```

- `--segment`: Force one visible segment, regardless of its candidacy.
- `--chunk`: Every candidate segment of one chunk.
- `--limit`: Cap on segments derived by one call. Integer. Default: `50`.

**HTTP:** `POST /api/analytics/re-derive`. Success: 200 · object with `derived`, `not_visible`, `remaining`.

### `winter hub analytics summary`

Read one of the canned counts or operational rollups. Only spend-chunks pages or streams; counts-files alone takes
--limit as a top-N. A filter DATASET does not take is refused.

```text
winter hub analytics summary DATASET [--graph GRAPH] [--source SOURCE] [--since TIME] [--until TIME] \
  [--extractor-version EXTRACTOR_VERSION] [--kind KIND] [--tool TOOL] [--subject-prefix SUBJECT_PREFIX] \
  [--node NODE] [--harness-id HARNESS_ID] [--harness-version HARNESS_VERSION] [--model MODEL] \
  [--effort EFFORT] [--project PROJECT] [--cursor CURSOR] [--limit N] [--ndjson] [--json] \
  [--tenant TENANT_ID] [--hub-url URL]
```

- `DATASET`: Choose one of `counts-agent-types`, `counts-files`, `counts-nodes`, `counts-skills`, `durations-graphs`,
  `durations-nodes`, `outcomes-nodes`, `spend-chunks`, `spend-graphs`, `spend-models`, `spend-nodes`.
- `--graph`: Scope to one workflow graph.
- `--source`: Scope to one work source, by id or slug, or hub.
- `--since`: Only records at/after this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.
- `--until`: Only records before this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.
- `--extractor-version`: The event-extraction version to read (defaults to the current version).
- `--kind`: Narrow to one event kind.
- `--tool`: Narrow to one tool name.
- `--subject-prefix`: Narrow to subjects with this prefix.
- `--node`: Narrow to one node id.
- `--harness-id`: Narrow to one harness family.
- `--harness-version`: Narrow to one harness version.
- `--model`: Narrow to one model.
- `--effort`: Narrow to one effort level.
- `--project`: Show only this project's records, by id or slug. Without it, every project of the tenant is shown.
- `--cursor`: Resume from a prior page's next_cursor (spend-chunks only); one call reads one page.
- `--limit`: Spend-chunks: max rows in one page (1-1000, default 200). counts-files: return only the top N paths by
  count, with complete counts (no default). Illegal with --ndjson. Integer.
- `--ndjson`: Stream spend-chunks as NDJSON to stdout, unpaged (spend-chunks only). Incompatible with
  --json/--cursor/--limit.

**HTTP:** `GET /api/analytics/{measure}/{dimension}`.

Split DATASET at its first hyphen. All summaries accept `--graph`, `--source`, `--since`, `--until`, `--project`,
`--harness-id`, `--harness-version` and `--model`. Reject other filters unless listed below. Counts also accept
`--effort` and `--extractor-version`.

| Dataset                                     | Additional options                                                                 |
| ------------------------------------------- | ---------------------------------------------------------------------------------- |
| `counts-files`                              | `--tool`, `--subject-prefix`, `--node`, `--limit` for the top N                    |
| `counts-skills`                             | `--node`                                                                           |
| `counts-agent-types`                        | `--kind`, `--tool`, `--subject-prefix`, `--node`                                   |
| `counts-nodes`                              | `--kind`, `--tool`, `--subject-prefix`                                             |
| `spend-chunks`                              | `--cursor` and `--limit` (default 200), or `--ndjson` without either paging option |
| Other duration, spend and outcome summaries | No additional filters or pagination                                                |

**Result:** For example, `counts-agent-types` selects `/api/analytics/counts/agent-types`. Only `spend-chunks` can
stream from `/api/analytics/spend/chunks/ndjson`. Do not combine `--ndjson` and `--json`.

### `winter hub traces replay`

Export again every step that closed and chunk that finished in [since, until). Spans keep the ids they were first
exported with, so the trace backend can drop duplicates, and ongoing export is unaffected. A range over the hub's
replay_max_window is sent in windows; a failure names the --since to resume from.

```text
winter hub traces replay --since TIME --until TIME [--dry-run] [--json] [--hub-url URL]
```

- `--since`: Only records at/after this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.
- `--until`: Only records before this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.
- `--dry-run`: Count what would be told; export nothing.

**HTTP:** `GET /api/traces/status` → `POST /api/traces/replay`. Success: 200 · object with `batches`, `chunks`,
`dry_run`, `spans`, `steps`.

**Result:** Read `replay_max_window_seconds` from trace status. Split the UTC range into consecutive windows. POST
`since`, `until` and `dry_run` for each, allowing 600 s. Stop at the first failure and give its start as the resume
point. JSON totals include `steps`, `chunks`, `spans`, `batches`, `windows` and `dry_run`.

### `winter hub traces status`

Whether tracing is on, the endpoint's origin, the cursor and its lag, the last export, and the last error. A credential
in the endpoint is never shown.

```text
winter hub traces status [--json] [--hub-url URL]
```

**HTTP:** `GET /api/traces/status`. Success: 200 · object with `cursor_at`, `endpoint`, `lag_seconds`, `last_error_at`,
`last_error_message`, `last_error_ongoing`, `last_export_at`, `last_export_span_count`, `receiver`, `rejected_setting`,
`rejected_value`, `replay_max_window_seconds`, `state`.

### `winter hub egress backfill`

Write the rows of [since, until) again, as the live export would have, without moving a cursor. The files carry backfill
in their names, each row lands in its own date's partition, and a loader keeps the copy with the latest exported_at. A
window over backfill_max_window is refused, not split.

```text
winter hub egress backfill --since TIME --until TIME [--dataset DATASET] [--dry-run] [--json] \
  [--hub-url URL]
```

- `--since`: Only records at/after this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.
- `--until`: Only records before this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.
- `--dataset`: Only this dataset: steps, invocations or events. Default: every configured one.
- `--dry-run`: Count what would be written; write nothing.

**HTTP:** `POST /api/egress/backfill`. Success: 200 · object with `datasets`, `dry_run`.

### `winter hub egress reset`

Move one dataset's cursor to --to. Forward skips the window for subsequent live export, but a pass already in progress
may still write files for it; back repeats it into new files. The move is recorded as an egress-cursor-reset event.

```text
winter hub egress reset --dataset DATASET --to TIME [--json] [--hub-url URL]
```

- `--dataset`: The dataset whose cursor moves: steps, invocations or events.
- `--to`: The instant the cursor moves to: a bare time is read in the caller's own local time; a time with Z or an
  offset is that instant. Not in the future.

**HTTP:** `POST /api/egress/reset`. Success: 200 · object with `dataset`, `direction`, `from_at`, `to_at`.

### `winter hub egress status`

Whether the export is on, its directory and format, each dataset's cursor and lag, the last pass and file, the last
error, and the free space.

```text
winter hub egress status [--json] [--hub-url URL]
```

**HTTP:** `GET /api/egress/status`. Success: 200 · object including `state`, `backfill_max_window_seconds`, `datasets`,
`directory`, `format`, `free_bytes`, `last_error_at`, `last_error_message`, `last_error_ongoing`.

### `winter hub chunk transcript get`

Show SEGMENT_ID of CHUNK_ID, turn by turn: each turn's time and kind, a tool turn's name, input and output, a subagent's
turns indented under the call that spawned it. Under --json, the segment as the hub stores it.

```text
winter hub chunk transcript get CHUNK_ID SEGMENT_ID [--json] [--tenant TENANT_ID] [--hub-url URL]
```

Hidden aliases: `show` and `read` in place of `get`.

**HTTP:** `GET /api/chunks/{chunk_id}/transcripts/{segment_id}`. Success: 200 · object with `final`, `segment_id`,
`truncated`, `turns`.

### `winter hub chunk transcript list`

List CHUNK_ID's transcript segments — id, node, epoch, turn range, whether it is closed or cut short, and size. A chunk
no worker has run lists none. Pass a segment id to `transcript get` to read it.

```text
winter hub chunk transcript list CHUNK_ID [--json] [--tenant TENANT_ID] [--hub-url URL]
```

**HTTP:** `GET /api/chunks/{chunk_id}/transcripts`. Success: 200 · object with `chunk_id`, `segments`.

## Flows

- Feed queries map runner and chunk to `runner_id` and `chunk_id`. Analytics maps graph and node to `graph_id` and
  `node_id`. Other filter names use underscores for hyphens. Omit unsupplied filters. Preserve the page object (`events`
  or `spend` and `next_cursor`) or summary wrapper in JSON. Text `counts-files --limit N` appends
  `top at most N paths; other paths may be omitted`.
- Re-derive always sends integer `limit` and optional `segment_id` or `chunk_id`. Giving both exits 1 before POST.
  `not_visible` prints `segment is not visible; nothing derived` and succeeds. Otherwise report derived and remaining
  counts. Never loop based on `remaining`.
- For multi-window replay in text mode print progress to stderr after each successful window. A replay failure gives the
  failed window's counts, using zero for missing `chunks`.
- Reset sends `dataset` and UTC `to`. Backfill sends `since`, `until`, `dataset` (null for all) and `dry_run`. A
  backfill failure reports `cause` and committed rows and files per dataset, or `nothing`, even in JSON mode.

Use inclusive `since` and exclusive `until`. Interpret bare times in the caller’s timezone and send UTC instants. Stream
one NDJSON record per line for the requested stream mode. A partial replay or backfill reports committed progress and
any continuation. Do not reset a dataset cursor to retry a backfill.
