# How the blizzard hub reconstitutes chunks from SQL, with measured statement counts

Paths are under `blizzard/`, measured on `master` at `15d04ff1e`. The probe that produced the counts is
[probe/test_reconstitution_probe.py](./probe/test_reconstitution_probe.py). Everything ran in-process against the
`build_hub` SQLite harness. No real hub was contacted.

---

## Part 1: The code path

### 1.1 The registry: `src/blizzard/hub/store/internal/fact_families.py`

- `Projection` (StrEnum) names six readings of a chunk's fact tables:
  - `FACTS`: the `ChunkFacts` load
  - `STATUS`: the tables `ChunkFacts.status()` reaches, plus the change probe over them
  - `TRACE`: `StepFacts`
  - `CLOSING`: closing-candidate pages
  - `EVENTS`: the activity feed
  - `TIMELINE`: the environment timeline
- `FACT_TABLES` declares each chunk-keyed table once, as a `FactTable`. A `FactTable` carries `family`, `chunk_key`,
  `row_id`, `fact_time`, its projections, and the `trace_by_time` and `ephemeral` flags.
- `EXCLUDED` lists the chunk-keyed tables that no projection reads (artifacts, findings, close intents, transcripts,
  cursors, …), each with its reason.
- The helpers `entries()`, `families()`, `family_tables()`, `tables()`, `status_family_tables()` and
  `ephemeral_tables()` derive table and family lists per projection.

The `FACTS` projection has 21 families over 24 tables:

| family              | table(s)                        | in STATUS? |
| ------------------- | ------------------------------- | ---------- |
| transitions         | transitions                     | yes        |
| decisions           | decisions, decision_resolutions | yes        |
| migrations          | chunk_migrations                | yes        |
| escalations         | escalations                     | yes        |
| restarts            | chunk_restarts                  | yes        |
| routes_released     | route_released                  | yes        |
| stopped             | chunk_stopped                   | yes        |
| operator_completed  | chunk_completed                 | yes        |
| epoch_owners        | epoch_owners                    | **no**     |
| promoted            | chunk_promoted, chunk_demoted   | yes        |
| leases              | lease_facts                     | yes        |
| routes_created      | route_created                   | yes        |
| route_tokens_minted | route_token_minted              | **no**     |
| questions           | questions, question_answers     | yes        |
| requeues            | requeues                        | yes        |
| pauses              | chunk_pause_facts               | yes        |
| usage               | usage_facts                     | **no**     |
| bounces             | chunk_bounces                   | **no**     |
| hub_node_polls      | hub_node_poll                   | **no**     |
| delivery_landed     | delivery_landed                 | **no**     |
| landed_repos        | delivery_repo_landed            | **no**     |

### 1.2 Family sets (`src/blizzard/hub/store/internal/chunk_fact_loading.py`)

- `ALL_FAMILIES` = `families(FACTS)`, all 21 families. It is the default for `load_facts`, `load_facts_for`, `facts_of`
  and `load_all_facts`.
- `STATUS_FAMILIES` = `families(STATUS)`, 14 families. It excludes `epoch_owners`, `route_tokens_minted`, `usage`,
  `bounces`, `hub_node_polls`, `delivery_landed` and `landed_repos`.
- `TICK_STATUS_FAMILIES` = `STATUS_FAMILIES` plus `usage` and `epoch_owners`, 16 families. It is what `status_facts_for`
  loads, and so what `status_facts_on` loads too.
- `MOVEMENT_FAMILIES` = transitions, migrations and restarts. Only `movement_facts_for` uses it.

### 1.3 Loading functions

- **`load_chunk_facts(conn, chunk_ids, families)`**
  - With `chunk_ids=None`, it runs one unbatched `_load_batch` over the whole tenant.
  - Otherwise it calls `_load_batch` once for each `id_batches(chunk_ids)` slice.
- **`id_batches`** (`src/blizzard/foundation/store/batching.py`) slices ids at `BATCH_SIZE = 500`. That bounds bind
  parameters per `IN`; it does not split the reads by family.
- **`load_pinned_chunk_facts(conn, pins)`** is for callers that already read the chunk row. Each `_load_batch` receives
  the `{chunk_id: graph_id}` pins, so the chunk row and its ephemeral probes are not read again. It always uses
  `ALL_FAMILIES`. Its only caller is `ChunkFactsStore.facts_of` (the detail loader).
- **`_load_batch(conn, batch, families, pins)`** issues these statements in order. "1" means one statement per batch.
  1. **Pins and ephemeral exclusion** (`graph_id_of_batch`, `src/blizzard/hub/store/internal/chunk_rows.py`). Skipped
     when pins are given.
     - `SELECT chunk_id, graph_id FROM chunks WHERE chunk_id IN batch`: 1 statement.
     - `ephemeral_ids_in`: 2 statements, one each on `chunk_grouped` and `chunk_deleted`. These are `IN` queries for a
       batch larger than one, or two `row_exists` probes for a single id.
     - With `batch=None`: an unfiltered scan of both ephemeral tables plus every `chunks` row.
  2. **transitions**: 1 statement, ordered by `(chunk_id, recorded_at)`. **migrations** and **restarts**: 1 statement
     each.
  3. **graph_nodes**: 1 statement per 500 graph ids, issued only if a movement family was requested. It builds the
     `(graph_id, node_id) → executor` map over every graph the movement rows or pins touch.
  4. **leases, epoch_owners, escalations, routes_created, routes_released, route_tokens_minted**: 1 statement each.
  5. **questions**: 2 statements, the answered-id join (`question_answers ⋈ questions`) plus the question rows.
  6. **decisions**: 1 statement for the rows. If any decision rows came back, 3 more follow, each batched at 500
     decision ids:
     - `_resolved_ids` on `decision_resolutions`
     - `_resolved_ids` on `chunk_restarts` by `decision_id`
     - `decision_closure_ids`, which runs `decisions WHERE NOT not_closed_clause`
  7. **requeues, pauses, usage, landed_repos, bounces, hub_node_polls, stopped, operator_completed**: 1 statement each.
  8. **promoted**: `currently_promoted_ats`. It issues one grouped newest-instant query on `chunk_promoted`, plus 1 on
     `chunk_demoted` only if something was promoted.
  9. **delivery_landed**: 1 statement.

**Statements per load** = `ceil(n/500) × (P + Σ statements of the requested families + conditional follow-ups)`.

- `P` is 3 without pins and 0 with them.
- For `ALL_FAMILIES` that comes to **24 + P** at minimum (no decisions, nothing promoted) and **28 + P** with promotions
  and decisions present: 27 or 30 for an unpinned load, 24 to 27 pinned.
- `STATUS_FAMILIES` takes 7 fewer statements and `TICK_STATUS_FAMILIES` 5 fewer.

The count does not depend on the number of chunks, up to 500 chunks or 500 decision ids.

**Rows: full history, no recency filter.**

- Every `_rows` call is `SELECT <all columns> FROM <table> WHERE chunk_id IN batch`.
  - No time window, no `LIMIT`, no "latest only".
  - The only narrowed projections are `stopped`, `completed` and `delivery_landed`, which select two or one columns.
- Only `promoted`/`demoted` (a per-chunk `max` instant) and `graph_nodes` (three columns) are aggregated or narrowed in
  SQL.
- So every lease, transition, epoch owner, usage row, poll, bounce and token row of every requested chunk is fetched and
  mapped into Python dataclasses on every load. Folding them (`usage_total`, `latest_epoch`, `status`, …) happens in
  Python.
- The probe confirms this: rows read grow linearly with history while the statement count stays flat (Part 2).

### 1.4 `src/blizzard/hub/store/internal/chunk_facts_store.py` (`ChunkFactsStore`)

| method                    | what it loads                                                                                                                                     |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| `load_facts(id)`          | `load_chunk_facts(conn, [id])`, all families, unpinned (27–30 statements)                                                                         |
| `facts_of(chunk)`         | `load_pinned_chunk_facts`, all families, pinned (24–27)                                                                                           |
| `load_all_facts()`        | whole tenant, unbatched, all families                                                                                                             |
| `load_facts_for(ids)`     | batched, all families                                                                                                                             |
| `movement_facts_for(ids)` | `MOVEMENT_FAMILIES`                                                                                                                               |
| `status_facts_for(ids)`   | `TICK_STATUS_FAMILIES` (22–25)                                                                                                                    |
| `load_live_statuses()`    | `_maybe_live_statuses`: one `chunks` select filtered by `maybe_live` and `NOT IN` ephemeral, then `STATUS_FAMILIES` over those ids                |
| `status_counts(project)`  | 2 `count(*)` statements (settled-stopped and settled-done, counted in SQL), plus `_maybe_live_statuses` (1 + 23). Terminal chunks are not loaded. |
| `done_since_count(since)` | 1 `count(*)` for settled done since, then the same `maybe_live` candidate select and `STATUS_FAMILIES` load again (1 + 23) for the residue        |
| `restarted_past`          | one `EXISTS` probe                                                                                                                                |

**Change probe.** `live_work_refs_signature` (in `src/blizzard/hub/store/internal/chunk_work_refs_store.py`, and per
tenant in `src/blizzard/hub/store/internal/hub_scoped_corpus.py`) is one statement of scalar subqueries. It takes
`count(*)` and `max(id)` over every `status_family_tables()` table, plus `chunk_work_refs` and the ephemeral tables.
`flow_lines_signature` covers the status tables alone. Sweeps use these signatures
(`src/blizzard/hub/domain/observability/forge_status.py`, `src/blizzard/hub/delivery/flow_driver.py`); no request route
does.

### 1.5 Other per-chunk reads

These are read outside the facts loader.

- **Chunk record**
  - `ChunkRecordStore.get` takes 4 statements: `chunk_row`, work refs, and 2 ephemeral `row_exists`.
  - `get_many(ids)` also takes 4.
  - `list_page` takes 2 (plus `newest_done` when `board_window=true`).
- **Graph pins** come from `chunks.graph_id`, through `graph_id_of_batch` or the caller's pins. The graph's node
  executors are read inside `_load_batch` (`graph_nodes`).
- **Graph names and nodes**: `GraphNames.prime` makes 2 statements (`load_graph_summaries`, `load_node_names`).
  `prime_graphs`/`get` reifies whole graphs: 5–6 statements over `graphs`, `graph_nodes`, `graph_choices`,
  `graph_edges`, `graph_sessions`, `graph_artifacts` and `graph_policy_facts`.
- **Work refs and live holders**: `LiveHolderReads.live_holders_with_facts`
  (`src/blizzard/hub/domain/chunk/live_reads.py`) works in two steps.
  - `ChunkWorkRefsStore.holder_candidates` (≈4 statements: refs by source plus ephemeral and settled-terminal filters).
  - `status_facts_for` over every candidate **not in `known`**, which is `TICK_STATUS_FAMILIES`.
- **Routes**: `routes_of_conn` / `route_of` / `routes_for` take 3 statements: newest `route_created`, newest
  `route_released`, and `route_environments`. This is separate from the `routes_created`/`routes_released` facts
  families, which hold the same rows.

---

## Part 2: Measurements

### 2.1 Fixture

The probe uses `build_hub` plus HTTP calls through `hub.client`.

- **Graph.** A `default-delivery` graph is posted with `build` (pass → `approve-gate`, fail → `build`) and
  `approve-gate` (human judgement). It has 2 nodes.
- **Chunks.** n chunks are ingested and promoted, each through `ingest()`. Every chunk except the "ready" ones is
  claimed on its own runner (`POST /api/fleet/routes`) and given a lease at epoch 1. `hub.clock` advances 1 minute
  between steps.
- **History.** Each claimed chunk then does `loops` build fail-loops. Each loop is a completion with `fail` and a new
  lease at the next epoch. Each epoch also gets `usage_per_epoch` `usage.recorded` facts.
- **Roles** cycle over 10 slots: ready, running, paused, restarted (`POST /api/chunks/{id}/restart`), gate (completion
  `pass` gives an open decision), question (`question.asked`), escalated (`escalation.recorded`), done
  (`POST /api/chunks/{id}/complete`), stopped (`POST /api/chunks/{id}/stop`), running.
- **Derived statuses** at n=20: running 6, waiting_on_human 4, needs_human 2, paused 2, ready 2, done 2, stopped 2.
- **Not covered**: migrations, bounces, hub-node polls, requeues, artifacts, PRs, flows/submissions and dependencies.
  The fixture has no rows for any of them, so the statements on those tables return 0 rows.

| fixture | n  | loops | usage/epoch | transitions | lease_facts | epoch_owners | usage_facts | route_created | route_token_minted |
| ------- | -- | ----- | ----------- | ----------- | ----------- | ------------ | ----------- | ------------- | ------------------ |
| A       | 20 | 0     | 0           | 2           | 18          | 20           | 0           | 18            | 18                 |
| B       | 20 | 3     | 3           | 56          | 72          | 74           | 216         | 18            | 18                 |
| C       | 40 | 3     | 3           | 112         | 144         | 148          | 432         | 36            | 36                 |

**Method.**

- Every route was called once to warm up before measuring.
- Statements were captured through `before_cursor_execute`. Each was attributed to the innermost `hub/api` frame and the
  first non-api `blizzard` frame it called. That is how the "source" labels below were made.
- "Rows read" re-runs each captured `SELECT` as `SELECT count(*) FROM (...)`, the same method as `count_rows_read`.
- For POST completions, rows read were not counted, because re-running the selects after the write would not reflect
  what the request saw.

### 2.2 Totals (statements / rows read)

| route                                                     | A (n20, no history) | B (n20, history) | C (n40, history) |
| --------------------------------------------------------- | ------------------- | ---------------- | ---------------- |
| GET /api/chunks                                           | 87 / 372            | 87 / 1044        | 87 / 2064        |
| GET /api/chunks?board_window=true                         | 88 / 374            | 88 / 1046        | 88 / 2068        |
| GET /api/chunk-counts                                     | 26 / 92             | 26 / 176         | 26 / 348         |
| GET /api/chunk-counts?done_since=…                        | 51 / 183            | 51 / 351         | 51 / 695         |
| GET /api/chunks/{id} (running chunk)                      | 57 / 23             | 57 / 44          | 57 / 44          |
| GET /api/chunks/{id} (gate chunk, open decision)          | 62 / 26             | 62 / 47          | 62 / 47          |
| GET /api/fleet/chunks/{id} (running)                      | 64 / 25             | 64 / 46          | 64 / 46          |
| GET /api/fleet/chunks/{id}/envelope (running)             | 45 / 23             | 45 / 44          | 45 / 44          |
| GET /api/fleet/chunk-statuses (all n ids)                 | 41 / 197            | 41 / 575         | 41 / 1145        |
| GET /api/fleet/chunk-statuses (1 id)                      | 37 / 14             | 37 / 35          | 37 / 35          |
| POST /api/fleet/chunks/{id}/completions (build fail-loop) | 121 / n.a.          | 121 / n.a.       | 121 / n.a.       |

- **Statement counts do not change with fleet size or history depth**, because one batch holds up to 500 chunks.
- **Rows read scale with fleet × history.** Doubling n doubles them (B → C). Three fail-loops with three usage rows each
  roughly triple the list's rows (A → B).
- The earlier probe measured 79 statements for the list over bare ingests. This fixture gives 87. The difference comes
  from conditional follow-up reads. For example, decision rows add 3 statements to each of the two facts loads (+6).

### 2.3 Breakdown by source (fixture B; the A and C counts are identical)

**GET /api/chunks: 87** (`list_chunks` in `src/blizzard/hub/api/chunks.py`, `ChunkViewAssembler.page` in
`src/blizzard/hub/api/chunk_views.py`)

| source                                                       | stmts      | notes                                                                                                             |
| ------------------------------------------------------------ | ---------- | ----------------------------------------------------------------------------------------------------------------- |
| page facts: `list_chunks → ChunkFactsStore.load_facts_for`   | 30         | all 21 families, unpinned (3 pin/ephemeral + 27)                                                                  |
| live holders: `page → LiveHolderReads.live_holders`          | 29         | ≈4 `holder_candidates` + **25 `status_facts_for` over the page's own live chunks again** (`TICK_STATUS_FAMILIES`) |
| project repo config: `ProjectRepoConfigs.resolve`            | 7          | links, positions, repositories, forges, retirements                                                               |
| graph reify: `GraphNames.prime_graphs → GraphStore.get_many` | 6          | whole pinned graph, for `graph_progress`                                                                          |
| routes: `ChunkRouteStore.routes_for`                         | 3          | newest created, newest released, environments                                                                     |
| records: `ChunkRecordStore.list_page`                        | 2          | page rows + work refs                                                                                             |
| delivery sources: `ChunkArtifactsStore.delivery_sources_for` | 2          |                                                                                                                   |
| urgencies: `UrgencyReading.get_many`                         | 2          |                                                                                                                   |
| graph names: `GraphNames.prime`                              | 2          | summaries + node names                                                                                            |
| dependencies, runner names, projects, flow places            | 1 each (4) |                                                                                                                   |
| (`board_window=true` adds `ChunkRecordStore.newest_done`)    | +1         |                                                                                                                   |

Rows in C (40 chunks): usage_facts 768 = 432 × ~1.8, epoch_owners 264, lease_facts 256, transitions 200, chunks 144,
route_created 100, chunk_work_refs 80, chunk_promoted 72, …

Repeated within the request:

- **The page's chunks' status-family facts are loaded twice.** `page()` calls `self._holders.live_holders(...)` without
  `known=facts`. Each page chunk is the candidate holder of its own pointer, so `status_facts_for` reloads all 16 TICK
  families for every live page chunk. That includes `usage` and `epoch_owners`, which liveness never reads. In B the
  request reads 384 usage_facts rows (216 + 168) out of 216 that exist.
- `chunks` is read 4 times: `list_page`, `graph_id_of_batch` twice, and holder candidates.
- `routes_created`/`routes_released` are read as facts and again by `routes_for`.
- `graph_nodes` is read in each facts load (executor map) and again by graph reify and name priming.

**GET /api/chunk-counts: 26** (all from `ChunkFactsStore.status_counts`)

- 2 `count(*)` statements: settled stopped and settled done.
- 1 `maybe_live` candidate select.
- 23 for `STATUS_FAMILIES` over the candidates: 3 pin/ephemeral and 20 family statements, including the 3 decision
  follow-ups.
- Terminal chunks are counted in SQL and never loaded. Live candidates are loaded with full lease and transition
  history.

**…?done_since=: 51**

- 26 from `status_counts`, as above.
- 25 from `done_since_count`: 1 settled-done count, 1 candidate select, 23 for the `STATUS_FAMILIES` load.
- **The same candidate set and the same status facts are read twice in one request.**

**GET /api/chunks/{id}: 57 (running) / 62 (gate)** (`ChunkDetailLoader._read` in `src/blizzard/hub/api/chunk_detail.py`,
all on one read transaction)

| source                                                                                                    | running | gate                        |
| --------------------------------------------------------------------------------------------------------- | ------- | --------------------------- |
| `ChunkFactsStore.facts_of` (pinned, all families)                                                         | 24      | 27 (+3 decision follow-ups) |
| `ProjectRepoConfigs.resolve`                                                                              | 5       | 5                           |
| `ChunkRecordStore.get`                                                                                    | 4       | 4                           |
| `LiveHolderReads.live_holders_with_facts`                                                                 | 4       | 4                           |
| `ChunkRouteStore.route_of`                                                                                | 3       | 3                           |
| `ChunkDecisionsStore.decision_for_chunk`                                                                  | 1       | 3                           |
| delivery sources 2, urgencies `by_id` 2, graph names 2                                                    | 6       | 6                           |
| deps, questions, runner names, artifacts, targets, project, flow places, resolutions, flow records, BEGIN | 10      | 10                          |

- The detail route avoids two re-reads. `facts_of` takes the pin from the already-read record. Live holders pass
  `known={chunk_id: facts}`, so there is no second status load when the chunk is its own pointer's only holder.
- It still re-reads some data:
  - questions (facts family, then `load_questions`)
  - decisions (facts family, then `decision_for_chunk` and `resolutions_for_chunk`)
  - route rows (facts `routes_*`, then `route_of`)

**GET /api/fleet/chunks/{id}: 64.** It is the same handler (`chunks_api.chunk_detail`), plus 7 runner-auth statements.
Those are `RunnerAuth._resolve → runner_for_token_hash` (1) and
`MachineCredentials.runner → RunnerRegistryStore.get_runner` (6: registration, paused, local pause, external usage,
misses, lifecycle).

**GET /api/fleet/chunks/{id}/envelope: 45** (`get_envelope` in `src/blizzard/hub/api/fleet.py`)

- `ChunkFactsStore.load_facts`: 27, all families, **unpinned**. It re-reads the `chunks` row and both ephemeral probes
  that `records.get` just read.
- `GraphStore.get` (reify pinned graph): 6
- `ChunkRecordStore.get`: 4
- `load_latest_artifacts`: 1
- runner auth: 7

**GET /api/fleet/chunk-statuses: 41 for n ids, 37 for 1 id** (`chunk_statuses` in
`src/blizzard/hub/api/chunk_statuses.py`, the runner tick's `ChunkStatusView` read)

- `status_facts_for` (TICK families): 25 for n ids, 22 for 1 id (no decision rows)
- `ChunkRecordStore.get_many`: 4
- `routes_for`: 3
- `resolved_choices`: 1 when a visit decision exists
- `ProjectStore.get_many`: 1
- runner auth: 7

Rows in B are 575 (usage 216, epoch_owners 74, leases 72, transitions 56, …). The whole usage history is read in order
to sum it.

**POST /api/fleet/chunks/{id}/completions: 121** (`submit_completion` in `src/blizzard/hub/api/fleet.py`, `ApplyService`
in `src/blizzard/hub/domain/execution/apply.py`, `ChunkFrameLoader.state_after_write` in
`src/blizzard/hub/api/chunk_frames.py`)

| source                                                                                                                                                                                                 | stmts           |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------- |
| `submit_completion → ChunkFactsStore.load_facts` (pre-apply, for `prev_status` and the apply input)                                                                                                    | 27              |
| `ApplyService._transition → ChunkFactsStore.load_facts` under the chunk lock                                                                                                                           | 27              |
| `ChunkFrameLoader.state_after_write → ChunkFactsStore.load_facts` (post-write frame)                                                                                                                   | 27              |
| rest of `ApplyService.apply`: fence (`latest_epoch`, `epoch_owner`, `owning_lease_id`), route-token check (`route_of`, 3), accepted transition/migration probes, lock, INSERT/UPDATE, `load_artifacts` | 17              |
| `GraphStore.get` (reify)                                                                                                                                                                               | 6               |
| `ChunkRecordStore.get`                                                                                                                                                                                 | 4               |
| frame enrichment: `route_of` 3 + runner names 1                                                                                                                                                        | 4               |
| runner auth + retired guard                                                                                                                                                                            | 7               |
| migration targets (`follow_latest`, `graph_id_of_enabled_name`)                                                                                                                                        | 2               |
| writes (INSERT transitions, UPDATE chunks, UPDATE tenants)                                                                                                                                             | (counted above) |

**81 of 121 statements (67%) are three full, unpinned `ChunkFacts` loads of the same chunk in one request.** Each one
also re-reads the `chunks` row and the ephemeral probes. The first (pre-lock) load is needed by the API layer only for
`prev_status` and as the apply input. The locked re-read is a deliberate rule, `bzh:write-reestablishes-read`.

---

## Part 3: Summary

### 3.1 Route → statements → source breakdown (fixture B; statements are identical in A and C)

| route                               | stmts                  | facts loads                                                                                 | other chunk reads                                                                                                | config / catalog / auth                                                              |
| ----------------------------------- | ---------------------- | ------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------ |
| GET /api/chunks                     | 87 (88 windowed)       | **59**: page `load_facts_for` 30 + live-holder `status_facts_for` 25 + holder candidates ≈4 | routes 3, records 2 (+1 windowed), delivery 2, deps 1, flow places 1                                             | repo config 7, graph reify 6, graph names 2, urgencies 2, projects 1, runner names 1 |
| GET /api/chunk-counts               | 26                     | **23** (`STATUS_FAMILIES` over `maybe_live`)                                                | 2 counts + 1 candidate select                                                                                    | —                                                                                    |
| GET /api/chunk-counts?done_since    | 51                     | **46** (two identical `STATUS` loads)                                                       | 3 counts + 2 candidate selects                                                                                   | —                                                                                    |
| GET /api/chunks/{id}                | 57 / 62                | **24 / 27** (pinned) + holders 4                                                            | record 4, route 3, decision 1–3, questions 1, resolutions 1, artifacts 1, delivery 2, targets 1, deps 1, flows 2 | repo config 5, graph names 2, urgencies 2, project 1, runner names 1, BEGIN 1        |
| GET /api/fleet/chunks/{id}          | 64                     | same as above                                                                               | same                                                                                                             | + runner auth 7                                                                      |
| GET /api/fleet/chunks/{id}/envelope | 45                     | **27** (unpinned)                                                                           | record 4, artifacts 1                                                                                            | graph reify 6, runner auth 7                                                         |
| GET /api/fleet/chunk-statuses       | 41 (n ids) / 37 (1 id) | **25 / 22** (TICK)                                                                          | records 4, routes 3, resolved choices 0–1                                                                        | projects 1, runner auth 7                                                            |
| POST …/completions                  | 121                    | **81** (3 × 27, unpinned)                                                                   | record 4, apply fence/route/probes/writes ≈17, frame route/names 4                                               | graph reify 6, migration targets 2, runner auth + retired guard 7                    |

### 3.2 Families loaded but not used by what the route renders

This is judged by reading the handler and view code. Where a family is marked unused, the full-history rows behind it
are fetched and then dropped.

| route                               | loaded set  | loaded but unused                                                                              | notes                                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| ----------------------------------- | ----------- | ---------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| GET /api/chunks (page facts)        | ALL (21)    | `route_tokens_minted`, `hub_node_polls`, `epoch_owners`                                        | `ChunkView.summary` uses status families, movement (current node, graph progress), `usage` (cost), `bounces`, `delivery_landed`/`landed_repos` (`DeliveryRead.of` → `landed_with`), and completion instants. It never calls `latest_epoch`, `RouteHistory.newest_token` or `hub_node_pending`. Uncertain: flow places could read hub-node polls (`src/blizzard/hub/domain/delivery/flows.py` uses `hub_node_poll_history`), but `FlowLineReads` reads its own facts, not the page's. |
| GET /api/chunks (live-holder load)  | TICK (16)   | `usage`, `epoch_owners`, and **the whole load for page chunks**                                | `resolve_live_holders` needs only `status()`, and the page already holds those facts. Passing `known=facts` would remove it, as the detail route already does.                                                                                                                                                                                                                                                                                                                       |
| GET /api/chunk-counts               | STATUS (14) | none by family                                                                                 | All are reached by `status()`. The waste is full history: every lease and transition of every live chunk is read to derive one status. The `done_since` variant repeats the whole load.                                                                                                                                                                                                                                                                                              |
| GET /api/chunks/{id}                | ALL (21)    | `route_tokens_minted` (uncertain)                                                              | Detail renders history (transitions, restarts, requeues, migrations), usage, bounces, pending hub poll, `latest_epoch` (epoch_owners), pause and escalation. Questions, decisions and routes are re-read by their own seams as well.                                                                                                                                                                                                                                                 |
| GET /api/fleet/chunks/{id}/envelope | ALL (21)    | `usage`, `bounces`, `hub_node_polls`, `route_tokens_minted`, `delivery_landed`, `landed_repos` | `Envelope.current` uses `admits` (status), `current_node`/`latest_movement`/`newest_transition` (movement), `epoch_floor` (leases, restarts, epoch_owners) and `entered_by_restart`. `TICK_STATUS_FAMILIES` minus `usage` would cover it. `usage` is the largest table.                                                                                                                                                                                                              |
| GET /api/fleet/chunk-statuses       | TICK (16)   | none by family                                                                                 | `ChunkStatusView` uses status, `open_pause`, `latest_epoch`, `restart_history`, `usage_total` and `current_visit_decision`. All usage rows are read in order to sum them (a SQL `SUM … GROUP BY chunk_id` would do).                                                                                                                                                                                                                                                                 |
| POST …/completions                  | ALL ×3      | likely `usage`, `delivery_landed`, `landed_repos` for the apply loads (uncertain)              | Apply uses movement, the fence (`latest_epoch`) and the route-token check (`RouteHistory.newest_token` → `route_tokens_minted`). It may consult `bounces` and `hub_node_polls` for re-escalation and hub-node arrival. The post-write frame load feeds the SSE frame and gate announcement, and its rendered fields were not traced. Treat this row as uncertain.                                                                                                                    |

### 3.3 Points of note

1. **Statement count = f(families, batches) only.** It is `ceil(n/500)` × roughly 24–30 for all families, about 20–23
   for STATUS and 22–25 for TICK. It is flat in n and in history depth.
2. **Rows read = every row of every requested family for every requested chunk.** There is no recency filter. Only
   promoted/demoted are aggregated in SQL. Rows scale with chunks × history (B → C doubled; A → B roughly tripled).
3. **Repeated reads within one request:**
   - list: page status facts twice; `chunks` 4 times
   - counts with `done_since`: the status load twice
   - completion: the full load three times
   - envelope and completion: the chunk row re-read by the unpinned `load_facts`
   - detail and list: route, question and decision rows read both as facts and by their own seams
4. **Cheap levers.** These are suggestions, not changes made:
   - Pass `known=facts` into `live_holders` from `ChunkViewAssembler.page`. That saves about 25 statements and all of
     the duplicate rows on the list.
   - Use `facts_of`/pinned loads where the record is already read (envelope, completion).
   - Load a narrower family set for the envelope.
   - Aggregate `usage` in SQL for the status and list reads.
   - Share the `maybe_live` candidate set and facts between `status_counts` and `done_since_count`.
