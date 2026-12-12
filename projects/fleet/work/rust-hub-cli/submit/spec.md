# Prepare and admit work

## Interfaces

`product:submit-parity`. Use `--hub-url URL`, then `BZ_HUB_URL`, then `http://127.0.0.1:8421`. Send the saved bearer for
that URL only. Where listed, `--tenant TENANT_ID` overrides `BZ_HUB_TENANT` and sets `X-Blizzard-Tenant`. With no
selector the Hub must resolve a single membership. Text is the default. `--json` returns the response body unless a
command specifies a projection or document format. Warnings go to stderr.

Brackets mark optional inputs. `...` repeats a value or option. Exit 0 on success, 2 for invalid usage and 1 for an
operational failure unless noted.

Example:

```sh
winter hub chunk ingest tracker:41 tracker:42 --project "$PROJECT" --tenant "$TENANT" --json
```

### `winter hub item create`

Author a fresh item at SOURCE, minting its resting chunk. --body-file may be '-' to read the body from stdin, so an
agent can pipe a composed spec without shell-quoting a multi-line markdown document.

```text
winter hub item create --title TITLE --body-file PATH [--priority VALUE] [--source SOURCE] \
  [--urgency URGENCY] [--project PROJECT] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--title`: The item's title.
- `--body-file`: Path to the item's body, or '-' for stdin.
- `--priority`: Stated priority (default normal). Choose one of `low`, `normal`, `high`.
- `--source`: Work source to author at, by id or slug (default 'hub', the one source with an editor).
- `--urgency`: The urgency the minted chunk takes, by id or slug (default: the tenant's default urgency).
- `--project`: The project the record belongs to, by id or slug. Needed only when the tenant holds several projects;
  with one, the record goes to it.

**HTTP:** `POST /api/work-sources/{source}/items`. Success: 201 · object with `author`, `body`, `chunk_id`, `closed_at`,
`closure`, `created_at`, `edited_at`, `label`, `ref`, `slug`, `source`, `stated_priority`, `title`, `web_url`.

**Result:** Read `--body-file -` from stdin. Print `created LABEL → chunk ID` or the created item and chunk as JSON.

### `winter hub item delete`

Withdraw the item at TOKEN (e.g. `hub:42`).

```text
winter hub item delete TOKEN [--yes] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--yes`: Skip the confirmation prompt.

**HTTP:** `DELETE /api/work-sources/{source}/items/{ref}`. Success: 200 · object with `author`, `body`, `closed_at`,
`closure`, `created_at`, `edited_at`, `label`, `ref`, `slug`, `source`, `stated_priority`, `title`, `web_url`.

**Result:** Split TOKEN on `:` or `#`. Confirm unless `--yes`; report the withdrawn item label.

### `winter hub item edit`

Edit the item at TOKEN (e.g. `hub:42`) in place — only the given fields change.

```text
winter hub item edit TOKEN [--title TITLE] [--body-file PATH] [--priority VALUE] [--json] \
  [--tenant TENANT_ID] [--hub-url URL]
```

- `--title`: Replace the title.
- `--body-file`: Replace the body from a path, or '-' for stdin.
- `--priority`: Replace the priority. Choose one of `low`, `normal`, `high`.

**HTTP:** `PATCH /api/work-sources/{source}/items/{ref}`. Success: 200 · object with `author`, `body`, `closed_at`,
`closure`, `created_at`, `edited_at`, `label`, `ref`, `slug`, `source`, `stated_priority`, `title`, `web_url`.

**Result:** Split TOKEN on `:` or `#` into a nonempty source and reference. Send only supplied edits.

### `winter hub chunk ingest`

Create one chunk for the entire ordered batch. Each POINTER is `source:ref`, `source#ref` or a work-item URL. Without
`--project`, all sources must identify a single project. Refuse unknown pointers, unlinked sources, retired or unknown
urgency and pointers already held by a live chunk.

```text
winter hub chunk ingest POINTER... [--project PROJECT] [--urgency URGENCY] [--json] [--tenant TENANT_ID] \
  [--hub-url URL]
```

- `POINTER`: One or more, in order.
- `--project`: The project to mint the chunk in, by id or slug. Without it, the project the pointers' work sources are
  linked to; needed when they name none or disagree.
- `--urgency`: The urgency the minted chunk takes, by id or slug (default: the tenant's default urgency).

**HTTP:** `POST /api/chunks`. Success: 201 · object with `chunk_id`, `project_id`, `project_name`, `project_slug`.

For the example above with `PROJECT=demo`, the request body is:

```json
{"tokens":["tracker:41","tracker:42"],"project":"demo"}
```

An example `--json` result for the whole batch:

```json
{"chunk_id":"ch_123","project_id":"pr_456","project_name":"Demo","project_slug":"demo"}
```

**Result:** Send `tokens` in argument order and omit absent `project` and `urgency`. Text:
`ingested N pointer(s) → chunk ID`. JSON supplies `chunk_id`, `project_id`, `project_name` and `project_slug`.
`pointer-already-held` names `existing_chunk_id`. Show input and default graph refusals in the Hub's own words. Never
auto-promote or retry the batch.

### `winter hub chunk group`

Merge MERGE_IDS into CHUNK_ID, which keeps its own status and gains their work items and dependencies. Refused when any
named chunk is claimed or finished, belongs to another project than CHUNK_ID, or the merged dependencies would close a
cycle.

```text
winter hub chunk group CHUNK_ID MERGE_ID... [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `MERGE_ID`: One or more, in order.

**HTTP:** `POST /api/chunks/{chunk_id}/group`. Success: 200 · object with `chunk_id`, `merged_chunk_ids`, `work_refs`.

**Result:** Send `merge_chunk_ids` in argument order. Return the surviving chunk ID and the merged IDs.

### `winter hub chunk set`

Change a chunk in one atomic edit. Supply at least one change. A claim locks the defaults and environment count. A graph
change also requires the first node. A completed or stopped chunk cannot change urgency.

```text
winter hub chunk set CHUNK_ID [--graph GRAPH] [--default-model DEFAULT_MODEL]... \
  [--default-effort DEFAULT_EFFORT] [--environments-wanted N] [--default-harnesses DEFAULT_HARNESSES]... \
  [--urgency URGENCY] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--graph`: Repin CHUNK's workflow graph to this graph id. Legal only while CHUNK has never moved.
- `--default-model`: Repin CHUNK's default model preference. Repeatable and ORDERED — the first entry that resolves at
  session mint wins. An entry is a `blizzard:` tier alias (frontier/advanced/basic) or a harness-native model name.
- `--default-effort`: Repin CHUNK's default effort.
- `--environments-wanted`: Set CHUNK's environment demand. Integer, `1<=N<=2147483647`.
- `--default-harnesses`: Repin CHUNK's default harness preference. Repeatable and ORDERED — the first entry that
  resolves at session mint wins.
- `--urgency`: Set CHUNK's urgency, by id or slug. Leaves its place in its list where it was.

**HTTP:** `PATCH /api/chunks/{chunk_id}`. Success: 202 · object with `chunk_id`, `default_effort`, `default_harnesses`,
`default_model`, `environments_wanted`, `graph_id`, `intended_migration`, `project_id`, `project_name`, `project_slug`,
`urgency`.

**Result:** Map `--graph` to `graph_id`. Send model and harness choices as ordered arrays. Omit unchanged properties.

### `winter hub chunk depend`

Declare that CHUNK_ID depends on PREREQUISITE_CHUNK_ID. CHUNK_ID waits until PREREQUISITE_CHUNK_ID is done. Declaring an
existing dependency changes nothing. Refused when CHUNK_ID can no longer be edited, the dependency would close a cycle,
or the prerequisite is ephemeral.

```text
winter hub chunk depend CHUNK_ID PREREQUISITE_CHUNK_ID [--by ACTOR] [--json] [--tenant TENANT_ID] \
  [--hub-url URL]
```

- `--by`: Ignored: the hub records the signed-in caller. (DEPRECATED)

**HTTP:** `POST /api/chunks/{chunk_id}/dependencies`. Success: 202 · object with `declared_at`, `declared_by`,
`dependency_id`, `dependent_chunk_id`, `prerequisite_chunk_id`, `released_at`, `released_by`.

### `winter hub chunk release-dependency`

Release CHUNK_ID's standing dependency on PREREQUISITE_CHUNK_ID. Refused when CHUNK_ID has no such dependency.

```text
winter hub chunk release-dependency CHUNK_ID PREREQUISITE_CHUNK_ID [--by ACTOR] [--json] \
  [--tenant TENANT_ID] [--hub-url URL]
```

- `--by`: Ignored: the hub records the signed-in caller. (DEPRECATED)

**HTTP:** `POST /api/chunks/{chunk_id}/dependencies/release`. Success: 202 · object with `declared_at`, `declared_by`,
`dependency_id`, `dependent_chunk_id`, `prerequisite_chunk_id`, `released_at`, `released_by`.

### `winter hub chunk promote`

Promote a not-ready CHUNK to ready so a runner may claim it. Promoting an already-ready chunk changes nothing. Refused
when CHUNK is done or stopped, or `--after` names a chunk outside the ready queue or CHUNK itself.

```text
winter hub chunk promote CHUNK_ID [--after AFTER] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--after`: Land right after this ready chunk; default is the queue tail.

**HTTP:** `POST /api/chunks/{chunk_id}/promote`. Success: 202 · object including `chunk_id`, `current_node_id`,
`graph_id`, `project_id`, `runner_id`, `workspace_id`, `status`, `work_refs`, `awaiting_external_merge`.

### `winter hub chunk demote`

Demote a ready CHUNK back to not-ready, keeping its id, history, edges, pin, and defaults. Demoting a chunk that is not
ready changes nothing. Refused when CHUNK is claimed, delivering, waiting on a human, or ended, or `--after` names a
chunk outside the backlog or CHUNK itself. Detach a claimed chunk first.

```text
winter hub chunk demote CHUNK_ID [--after AFTER] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--after`: Land right after this backlog chunk; default is the backlog tail.

**HTTP:** `POST /api/chunks/{chunk_id}/demote`. Success: 202 · object including `chunk_id`, `current_node_id`,
`graph_id`, `project_id`, `runner_id`, `workspace_id`, `status`, `work_refs`, `awaiting_external_merge`.

### `winter hub chunk delete`

Delete CHUNK, withdrawing every open hub item it holds. Irreversible, so confirms first unless `--yes`. Refused when
CHUNK is claimed, done or stopped, or a prerequisite of another chunk, which the refusal names.

```text
winter hub chunk delete CHUNK_ID [--by ACTOR] [--yes] [--json] [--tenant TENANT_ID] [--hub-url URL]
```

- `--by`: Ignored: the hub records the signed-in caller. (DEPRECATED)
- `--yes`: Skip the confirmation prompt.

**HTTP:** `DELETE /api/chunks/{chunk_id}`. Success: 202 · object with `chunk_id`.

## Flows

- Strip one leading `github:` from each ingest pointer and warn on stderr per occurrence. On a held pointer, identify it
  and `existing_chunk_id` for ingest or item creation.
- For item edit and delete split at the first `:`, falling back to the first `#` if needed. Trim both halves and require
  two nonempty parts (exit 2). Item edit maps `--priority` to `stated_priority` and sends `{}` for no edits. Item DELETE
  has no body; chunk DELETE sends `{}`. Declining either confirmation aborts before dispatch.
- Chunk set requires at least one change (exit 2); send only `graph_id`, `environments_wanted`, `default_model`,
  `default_effort`, `default_harnesses` and `urgency` as selected. Dependency refusals distinguish uneditable status, a
  cycle, an ephemeral prerequisite and a missing standing dependency.

`item create` sends `title`, the file contents as `body`, `stated_priority` and optional `urgency`. Put `project` in the
query string. `item edit` sends only supplied fields. For dependencies send `prerequisite_chunk_id`; for grouping send
`merge_chunk_ids`. For promotion and demotion, `--after CHUNK` sends `after_chunk_id`; otherwise omit the body.

An item is a source record. A chunk is the unit the runner can claim. Authoring an item creates its resting chunk;
ingestion groups external references into one new chunk. Use the returned `chunk_id` for subsequent edits. Promote
explicitly after prerequisites and defaults are correct. Refusal at any step stops the sequence.
