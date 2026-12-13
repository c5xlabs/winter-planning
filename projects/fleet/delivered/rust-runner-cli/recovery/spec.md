# Recover a session held on a runner

## Interfaces

`product:recovery-parity`. `--dir DIRECTORY` selects HTTP over `DIRECTORY/host.sock` (default `BZ_RUNNER_DIR`, then
cwd). Where listed, `--runner-url URL` selects TCP (`BZ_RUNNER_URL`). Two explicit transport options conflict. Explicit
input beats environment, then default; an environment tie selects the socket. `--runner RUNNER` matches a name or ID
from `GET /api/host/runners`. Without it, a runner-scoped operation requires exactly one record. Never fall back to a
stopped store.

Brackets mark optional inputs. `...` repeats a value or option. Exit 0 on success, 2 for invalid usage and 1 for an
operational failure unless noted.

Example:

```sh
winter runner transcript list "$CHUNK" --runner "$RUNNER_ID" --json
```

### `winter runner takeover`

Take over a chunk this runner holds: resume its session interactively in this terminal. The runner leaves the chunk
alone until the session exits, and an interrupted session still ends the takeover. Refused when this runner holds no
environment for the chunk, a takeover is already open, there is no session to resume, a worker is running (unless
`--force`), or its result is still waiting to reach the hub.

```text
winter runner takeover CHUNK_ID [--force] [--end] [--dir DIRECTORY] [--runner-url URL] [--runner RUNNER]
```

- `--force`: End a running worker instead of refusing.
- `--end`: End the chunk's open takeover instead of starting a session — the recovery for a stranded one. The runner
  resumes driving the chunk's session, and `runner requeue` is no longer refused for a takeover. Reports nothing open,
  exiting 0, when none is.

**HTTP:** `POST /runners/{runner_id}/api/chunks/{chunk_id}/takeovers` →
`PATCH /runners/{runner_id}/api/chunks/{chunk_id}/takeovers/{takeover_id}`; `--end` uses
`GET /runners/{runner_id}/api/takeovers` before PATCH instead of acquiring.

Acquire returns 201 with `takeover_id`, `command`, `env`, `workdir`, `harness_id`. Release returns 200 with `ended`,
`takeover_id`.

**Result:** Reject `--force` with `--end`. POST `{"force":false}` by default, true for `--force`. Announce the chunk,
`workdir` and `command`. Run that shell command in the foreground there, overlaying `env` on the operator environment.
PATCH without a body in cleanup; return the child exit code if cleanup succeeds. For `--end`, close the first `items`
entry matching `chunk_id`; no match or a `takeover-ended` race succeeds. `takeover-not-found` fails.

### `winter runner requeue`

Hand a needs_human chunk back to this runner after a human has worked it: one more try at its current node, with its
retry budget carried over. The runner keeps its claim, so the chunk never returns to the hub's queue. Refused while a
takeover of the chunk is open, when the chunk is not needs_human, or when this runner holds no environment for it;
repeating a pending requeue changes nothing.

```text
winter runner requeue CHUNK_ID [--dir DIRECTORY] [--runner-url URL] [--runner RUNNER]
```

**HTTP:** `POST /runners/{runner_id}/api/chunks/{chunk_id}/requeues`. Success: 202 · object with `chunk_id`, `requeued`.

**Result:** On success identify the chunk and its fresh attempt at the current node. Do not move it to the Hub queue.

### `winter runner transcript get`

Show SEGMENT_ID of CHUNK_ID as this runner holds it, turn by turn: each turn's time and kind, a tool turn's name, input
and output, a subagent's turns indented under the call that spawned it. Reads the running runner, so the host must be
up. Refused when the harness that recorded the segment is not installed here.

```text
winter runner transcript get CHUNK_ID SEGMENT_ID [--json] [--dir DIRECTORY] [--runner-url URL] \
  [--runner RUNNER]
```

- `--json`: Print the response body as JSON.

Hidden aliases: `show` and `read` in place of `get`.

**HTTP:** `GET /runners/{runner_id}/api/chunks/{chunk_id}/transcripts/{segment_id}`. Success: 200 · object with `final`,
`segment_id`, `truncated`, `turns`.

### `winter runner transcript list`

List the transcript segments this runner holds for CHUNK_ID — id, node, epoch, turn range, whether it is closed or cut
short, and size. Reads the running runner, so the host must be up. A chunk this runner never ran lists none. Pass a
segment id to `transcript get` to read it.

```text
winter runner transcript list CHUNK_ID [--json] [--dir DIRECTORY] [--runner-url URL] [--runner RUNNER]
```

- `--json`: Print the response body as JSON.

**HTTP:** `GET /runners/{runner_id}/api/chunks/{chunk_id}/transcripts`. Success: 200 · object with `chunk_id`,
`segments`.

### `winter runner traces replay`

Export again the spans of every node-step run that ended in [since, until), under their original span ids, so a span the
trace backend already holds is not duplicated; ongoing export is unaffected. A range over replay_max_window is sent in
windows; a failure names the --since to resume from.

```text
winter runner traces replay --since TIME --until TIME [--dry-run] [--json] [--dir DIRECTORY] \
  [--runner-url URL] [--runner RUNNER]
```

- `--since`: Only records at/after this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.
- `--until`: Only records before this instant: a bare time is read in the caller's own local time, one ending Z or
  +hh:mm is that instant.
- `--dry-run`: Count what would be told; export nothing.
- `--json`: Print the response body as JSON.

**HTTP:** `GET /runners/{runner_id}/api/traces/status` → `POST /runners/{runner_id}/api/traces/replay`. Success: 200 ·
object with `batches`, `dry_run`, `leases`, `spans`.

**Result:** Read `replay_max_window_seconds` from trace status. Split the UTC range into consecutive windows. POST
`since`, `until` and `dry_run` for each, allowing 600 s. Stop at the first failure and give its start as the resume
point. JSON totals include `leases`, `spans`, `batches`, `windows` and `dry_run`.

### `winter runner traces status`

Whether tracing is on, the endpoint's origin, the cursor and its lag, the last export, and the last error. A credential
in the endpoint is never shown.

```text
winter runner traces status [--json] [--dir DIRECTORY] [--runner-url URL] [--runner RUNNER]
```

- `--json`: Print the response body as JSON.

**HTTP:** `GET /runners/{runner_id}/api/traces/status`. Success: 200 · object with `cursor_at`, `endpoint`,
`harness_telemetry`, `lag_seconds`, `last_error_at`, `last_error_message`, `last_error_ongoing`, `last_export_at`,
`last_export_span_count`, `receiver`, `rejected_setting`, `rejected_value`, `replay_max_window_seconds`, `state`.

## Flows

Transcript and trace JSON use two-space indentation. For multi-window replay in text mode buffer window progress until
all calls succeed, then write it to stderr before stdout totals. Failure discards buffered lines. For a failed replay
report partial `leases`, `spans`, `batches` from the failed window; distinguish unavailable replay from a refused
window.

A takeover holds the chunk until the foreground child exits. Release the exact acquired takeover in cleanup even if the
child cannot start. If release fails, keep the chunk and takeover identity available for explicit recovery. Requeue only
after release. Trace replay reads status first and uses a 600 s timeout for the replay call.
