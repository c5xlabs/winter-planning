# The chunk model today, and what it costs to read

How the hub models a chunk, how it rebuilds one from the database, and who reads which part of it. Read on `master` at
`15d04ff1e`; paths are under `blizzard/src/blizzard/`. Three detailed reports sit beside this one:

| Report                                         | Holds                                                                         |
| ---------------------------------------------- | ----------------------------------------------------------------------------- |
| [domain-model.md](./domain-model.md)           | Every `ChunkFacts` family and method, the status ladder, ports, write paths   |
| [reconstitution.md](./reconstitution.md)       | The loader statement by statement, and measured statements and rows per route |
| [consumers.md](./consumers.md)                 | Every wire view, route, web panel, worker verb, and CLI command, by field     |
| [probe/](./probe/test_reconstitution_probe.py) | The probe that measured the routes, runnable against any blizzard checkout    |

## The model

A chunk is two types, both in `hub/domain/chunk/model.py`.

- **`Chunk` is the stored record.** Ten fields: id, graph pin, work refs, minted time, model, effort and harness
  defaults, intended migration, project, urgency, and environments wanted. It derives nothing; status, node, and cost
  are not on it.
- **`ChunkFacts` is everything that happened to the chunk.** One frozen dataclass of 24 fields, 21 of them fact families
  read from 24 tables (29 registry entries). It carries 53 public methods: status and verb legality, movement and graph
  position, questions, gates and escalations, landing, hub-node polls, bounces, cost, leases, routes, and epochs. Every
  derived fact about a chunk is a method on this one type.

The families group into the concepts a split would name:

| Concept   | Families                                                                             | Tables                                                                                     |
| --------- | ------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------ |
| Lifecycle | `promoted`, `pauses`, `stopped`, `operator_completed`                                | `chunk_promoted`, `chunk_demoted`, `chunk_pause_facts`, `chunk_stopped`, `chunk_completed` |
| Movement  | `transitions`, `migrations`, `restarts`, `requeues`                                  | `transitions`, `chunk_migrations`, `chunk_restarts`, `requeues`                            |
| Claim     | `leases`, `epoch_owners`, `routes_created`, `routes_released`, `route_tokens_minted` | `lease_facts`, `epoch_owners`, `route_created`, `route_released`, `route_token_minted`     |
| Asks      | `questions`, `decisions`, `escalations`                                              | `questions`, `question_answers`, `decisions`, `decision_resolutions`, `escalations`        |
| Delivery  | `delivery_landed`, `landed_repos`, `hub_node_polls`                                  | `delivery_landed`, `delivery_repo_landed`, `hub_node_poll`; PRs come from artifact markers |
| Bounces   | `bounces`                                                                            | `chunk_bounces`                                                                            |
| Spend     | `usage`                                                                              | `usage_facts`                                                                              |

### Status reads four concepts

`status()` is a nine-rung ladder, first match wins. It reads 14 families, the `STATUS` projection:

| # | Result             | Reads                                                                                     |
| - | ------------------ | ----------------------------------------------------------------------------------------- |
| 1 | `stopped`          | Lifecycle: stopped, completed                                                             |
| 2 | `done`             | Lifecycle: completed; Movement: newest movement is the terminal transition                |
| 3 | `needs_human`      | Asks: escalations; closed by a later lease (Claim), requeue or restart (Movement), or end |
| 4 | `waiting_on_human` | Asks: an open question or an open gate decision                                           |
| 5 | `paused`           | Lifecycle: newest pause fact                                                              |
| 6 | `not_ready`        | Lifecycle: promoted; Claim: no live route                                                 |
| 7 | `delivering`       | Movement: newest movement enters a hub-executed node                                      |
| 8 | `running`          | Claim: live route                                                                         |
| 9 | `ready`            | Nothing                                                                                   |

Status never reads Delivery, Bounces, Spend, epoch owners, or route tokens. Each rung needs only the newest fact of a
family or whether an open fact is still open, never a family's whole history. Verb legality (`admits`), the terminal
verdict a fenced write is handed, and `delivering_at` all go through `status()` and inherit its reach. Dependency,
blocked, and neighborhood derivations already take a map of statuses, not facts.

### Narrowed loads return the same type

The loader can load a subset of families: `STATUS` (14), `TICK_STATUS_FAMILIES` (16: status plus usage and epoch
owners), and `MOVEMENT_FAMILIES` (3, hand-written). Each returns a `ChunkFacts` with the other families left empty. A
movement-only `ChunkFacts` answers `usage_total()` with zero and `status()` with a wrong status, without error. The one
guard is a test that the seven non-status families do not change `status()`; nothing checks that a caller's methods stay
inside the families it loaded (`bzh:bulk-reconstitution` asks that the set be named at the seam, and leaves the check to
the caller).

The runner already does the other thing. It has no chunk entity; a rule takes a typed scope that names exactly the facts
it reads, such as `TakeoverOpenScope` in `runner/lifecycle/takeover.py`, built at the edge (`bzh:domain-takes-objects`).

## Reconstitution

`load_chunk_facts` (`hub/store/internal/chunk_fact_loading.py`) issues one `SELECT * FROM <table> WHERE chunk_id IN
(…)`
per requested family, per batch of 500 chunk ids, plus 3 statements to read graph pins and exclude deleted or grouped
chunks, a `graph_nodes` read for movement executors, and up to 3 follow-ups when decision rows exist.

- **A full load is 27 to 30 statements; a status load about 23; the tick load about 25.** A load whose caller passes the
  graph pin it already read saves 3.
- **The count is flat in fleet size and history depth.** It changes only past 500 ids.
- **Rows are every row of every requested family of every requested chunk.** No recency filter, no limit. Only promoted
  and demoted are reduced in SQL, to a newest instant per chunk. Every lease, transition, usage row, poll, and token row
  is mapped to a dataclass and folded in Python.

### Measured per route

The probe built a hub in process, with 20 or 40 chunks on a two-node graph spread over every status. Fixture A has no
history; B has three fail loops per claimed chunk with three usage rows per epoch; C is B with 40 chunks. Migrations,
bounces, hub-node polls, PRs, flows, and dependencies were not seeded, so real chunks read more rows than these.

| Route                                     | Statements | Of which facts loads                        | Rows read A / B / C |
| ----------------------------------------- | ---------- | ------------------------------------------- | ------------------- |
| `GET /api/chunks` (board list)            | 87         | 59: page load 30, again for live holders 29 | 372 / 1044 / 2064   |
| `GET /api/chunk-counts`                   | 26         | 23                                          | 92 / 176 / 348      |
| `GET /api/chunk-counts?done_since=`       | 51         | 46: the same load twice                     | 183 / 351 / 695     |
| `GET /api/chunks/{id}` (detail)           | 57 to 62   | 24 to 27, pinned                            | 23 / 44 / 44        |
| `GET /api/fleet/chunks/{id}` (worker)     | 64         | 24 to 27, plus 7 runner auth                | 25 / 46 / 46        |
| `GET /api/fleet/chunks/{id}/envelope`     | 45         | 27, unpinned                                | 23 / 44 / 44        |
| `GET /api/fleet/chunk-statuses` (tick)    | 41         | 25                                          | 197 / 575 / 1145    |
| `POST /api/fleet/chunks/{id}/completions` | 121        | 81: the full load three times               | not measured        |

Reads repeated inside one request:

- **The board list loads its own chunks' status facts twice.** `ChunkViewAssembler.page` asks for live holders without
  passing the facts it holds, so every live chunk on the page is reloaded with the tick families. The detail route
  already passes them.
- **A completion loads the chunk's full facts three times:** before the apply, under the chunk lock, and after the write
  for the change frame. The locked load is required (`bzh:write-reestablishes-read`); the other two are not.
- **The envelope and the completion reload the chunk row** their unpinned facts load could have taken from the record
  already read.
- **Counts with `done_since` repeat the whole status load.**
- **Questions, decisions, and routes are read twice on the detail route**, once as fact families and again through their
  own stores.

Families loaded and never used by the route that loaded them: route tokens, hub-node polls, and epoch owners on the
board list; usage, bounces, polls, route tokens, and landing on the envelope; usage and epoch owners on the live-holder
reload. The tick reads every usage row to add them up.

## Who reads what

No consumer uses all of a chunk. Each reads a short summary of a few concepts or the full history of one or two.

| Consumer                                 | Reads today                 | Uses                                                                                    |
| ---------------------------------------- | --------------------------- | --------------------------------------------------------------------------------------- |
| Board cards, runners page, CLI list      | `ChunkSummary` per chunk    | Record; status; current node, route, graph progress; cost total; open PRs, flow places  |
| Delivery page                            | the same list               | as the board, plus closed PRs, landed, latest bounce, bounce count                      |
| Lane counts                              | `ChunkCountsView`           | status counts                                                                           |
| Detail header and actions                | the whole `ChunkDetail`     | Record; status, pause, verb gates; route, current node; dependents                      |
| Detail timeline and node history         | the whole `ChunkDetail`     | full Movement, Bounces, per-step usage, artifacts                                       |
| Detail asks, escalation, delivery panels | the whole `ChunkDetail`     | full Asks; full Delivery with the pending hub poll                                      |
| Delivery drawer                          | the whole `ChunkDetail`     | full Delivery with the flow record, full Bounces, transitions, artifacts                |
| Runner tick                              | `ChunkStatusView` per chunk | status, pause, route, latest epoch, restart epochs, cost total, current-visit decision  |
| Worker step                              | `NodeEnvelope`              | current node, epoch, work refs, latest artifacts                                        |
| Worker `history`, `asks`, `notes` verbs  | the whole `ChunkDetail`     | full Movement and Bounces; full Asks; people's notes on restarts, requeues, resolutions |

Two consumers already have shapes of their own: the runner tick (`ChunkStatusView`, over the tick load) and the worker
step (`NodeEnvelope`). The worker's `history`, `asks`, `notes`, and `artifacts --all-epochs` verbs fetch the whole
`ChunkDetail` and decode a slice of it by field name, so a renamed field is a worker break.

Live updates invalidate whole objects. A `chunk-changed`, question, decision, or flow event stales the chunk's whole
`ChunkDetail` and the whole drained board list, whatever concept changed.

## What a split has to keep

- Status stays derived from facts (`bzh:facts-not-status`) and gives the same result for the same facts.
- Every fact table stays declared once, in `hub/store/internal/fact_families.py` (`bzh:fact-families-declared`).
- A write that acts on a decision re-reads, under its lock, the facts the decision read
  (`bzh:write-reestablishes-read`).
- `UsageTotal.of_grouped_sums` already applies the cost contract to sums grouped in SQL, the one existing case of a
  summary counted by the database and interpreted by the domain.
- The concept write ports already exist one per concept under `hub/domain/chunk/ports/`; only the read side is one
  model.
