# Carry a worker assignment across sessions

## Interfaces

`product:leases-parity`. Use `BLIZZARD_RUNNER_URL` as the base URL. It already contains the runner prefix. Substitute
`BLIZZARD_LEASE_ID` for `{lease_id}` and pass `BLIZZARD_LEASE_TOKEN` as `X-Blizzard-Lease-Token`. No operator session or
target flags. GET timeout: 30 s; POST timeout: 5 s.

Brackets mark optional inputs. `...` repeats a value or option. Exit 0 on success, 2 for invalid usage and 1 for an
operational failure unless noted.

Example:

```sh
winter runner ask "Which branch?" --options "main|release"
```

### `winter runner work-items`

Read a chunk's work items from its tracker, printed as JSON, one entry per pointer.

```text
winter runner work-items CHUNK_ID
```

**HTTP:** `GET /api/chunks/{chunk_id}/work-items`. Success: 200 · object with `items`.

### `winter runner pm-items`

Deprecated alias for `winter runner work-items`. Kept working, hidden from `--help`: it warns on stderr and delegates
with identical behavior.

```text
winter runner pm-items CHUNK_ID
```

**HTTP:** `GET /api/chunks/{chunk_id}/work-items`. Success: 200 · object with `items`.

### `winter runner chunk asks`

Read every question asked on this chunk, with its answer, as JSON — oldest-first, open and answered alike, each row
naming the asking node. A person's answer binds every later session on the chunk: read this before asking again, and
never contradict an answer.

```text
winter runner chunk asks
```

**HTTP:** `GET /api/leases/{lease_id}/asks`. Success: 200 · array of records with `answer`, `answered`, `answered_at`,
`answered_by`, `asked_at`, `epoch`, `node`, `options`, `question`, `question_id`.

### `winter runner chunk history`

Read this chunk's own transition history as kind-discriminated JSON — the merged, oldest-first timeline, one row per
accepted transition, cross-graph migration, delivery bounce, gate resolution, hub requeue, or restart, each carrying its
own `kind`. The in-flight node-step this call is part of is not there yet: a transition is recorded only once an attempt
completes.

```text
winter runner chunk history
```

**HTTP:** `GET /api/leases/{lease_id}/history`. Success: 200 · array of records with `by`, `cause`, `choice`, `detail`,
`epoch`, `from_node`, `graph_name`, `kind`, `note`, `recorded_at`, `to_node`.

### `winter runner chunk notes`

Read every note a person left on this chunk resolving a gate, requeueing it, or restarting it, as JSON — oldest-first,
each row carrying its `kind` and who left it. A person's note binds every later session on the chunk as an answer does:
never contradict one.

```text
winter runner chunk notes
```

**HTTP:** `GET /api/leases/{lease_id}/notes`. Success: 200 · array of records with `by`, `choice`, `kind`, `node`,
`note`, `recorded_at`.

### `winter runner ask`

Ask a question, then exit — the question is recorded before this returns, and its id printed.

```text
winter runner ask PROMPT [--options CHOICES]
```

- `--options`: Pipe-separated answer options.

**HTTP:** `POST /api/leases/{lease_id}/asks`. Success: 201 · object with `lease_id`, `question_id`, `recorded`.

**Result:** Send `question` and, only for nonempty `--options`, an `options` array split on `|`, dropping empty elements
without trimming whitespace. Print only `question_id` (blank line if absent). On refusal exit nonzero.

### `winter runner heartbeat`

Report that this worker is still alive (identity from the environment). Fails **soft**: a missing identity or an
unreachable runner is reported to stderr and this still exits 0.

```text
winter runner heartbeat
```

**HTTP:** `POST /api/heartbeat`. Success: 200 · object with `lease_id`, `recorded`.

**Result:** Send `lease_id` in the request body. No success text. Missing identity or transport failure warns on stderr
but exits 0.

### `winter runner session-end`

Record the session's exit (identity from the environment) — the worker's "declared done" signal. Fails **soft**, like
the heartbeat.

```text
winter runner session-end
```

**HTTP:** `POST /api/leases/{lease_id}/session-end`. Success: 200 · object with `lease_id`, `recorded`.

**Result:** Skip silently before identity checks when `BLIZZARD_ELICITATION` is nonempty. Otherwise POST without a body.
No success text. This does not mark the chunk done.

## Flows

Use the injected URL, not host discovery. `work-items` and `pm-items` address a chunk directly and need no lease ID.
Other operations require the injected lease ID. Echo the response text plus a newline for reads, preserving the `items`
object for tracker content and the bare arrays for asks, history and notes. For both hooks, missing identity, HTTP
refusal and transport failure print the reason followed by `; skipping` on stderr and exit 0.
