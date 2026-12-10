# The chunk domain model today, as the code says

Paths are under `blizzard/`, read on `master` at `15d04ff1e`. Counts are tallies from reading the code; re-check one
before quoting it in a spec.

## 0. Shape in one paragraph

A "chunk" is two types. `Chunk` is a small stored record (10 fields). `ChunkFacts` is one frozen dataclass holding
**every** fact family about the chunk (24 fields, 21 families, 53 public methods/properties); status, movement, asks,
delivery, bounces, usage, routes and epochs are all derived from it. Every narrowed load returns the same `ChunkFacts`
type with unrequested families left at their empty defaults. Nothing in the type system says which methods are valid on
which narrowing; the only guard is a set-membership registry plus tests. Wide read types (`ChunkSummary`, `ChunkDetail`,
`ChunkStatusView`) are assembled in `src/blizzard/hub/api/` from `Chunk` + `ChunkFacts` + other reads.

## 1. `Chunk` (the stored record)

File: `src/blizzard/hub/domain/chunk/model.py`, `class Chunk` (frozen dataclass, `@domain_model`). Written through
`IWriteChunkRecordRepository` (`ports/record.py`); table `chunks`.

| Field                 | Type                      | Notes                                                                        |
| --------------------- | ------------------------- | ---------------------------------------------------------------------------- |
| `chunk_id`            | str                       |                                                                              |
| `graph_id`            | str                       | the pin; changed in place by `set_graph` (and by migration)                  |
| `work_refs`           | list[WorkRef]             | stored in `chunk_work_refs` (not a fact family); `originating_ref()` = first |
| `minted_at`           | datetime                  |                                                                              |
| `default_model`       | list[str]                 | per-chunk preference                                                         |
| `default_effort`      | str or None               |                                                                              |
| `default_harnesses`   | list[str]                 |                                                                              |
| `intended_migration`  | IntendedMigration or None | standing intent; `set_intended_migration`                                    |
| `project_id`          | ProjectId or None         | never changes after mint; `require_project()`                                |
| `urgency_id`          | UrgencyId or None         | overwritten in place by `set_urgency`                                        |
| `environments_wanted` | int (default 1)           | validated in `__post_init__`; `set_environments_wanted`                      |

Holds: identity, pin, intent/preferences, work refs, project, urgency. Derives nothing about progress. Status, current
node, cost, bounces etc. are NOT on it. Companions in the same file: `ChunkDraft` / `draft_chunk` / `mint_chunk`
(minting), `WorkRef`, `IntendedMigration`, `ChunkProjectMissing`.

## 2. `ChunkFacts`

File: `src/blizzard/hub/domain/chunk/model.py`, `class ChunkFacts` (frozen, "a pure function of this aggregate — the
unit tests build it directly, no store"). Loaded by `src/blizzard/hub/store/internal/chunk_fact_loading.py`
(`load_chunk_facts` -> `_load_batch`). Registry: `src/blizzard/hub/store/internal/fact_families.py` (`FACT_TABLES`, 29
entries; `EXCLUDED`, 16 chunk-keyed tables no projection reads).

### 2a. Fields -> family -> table(s)

24 fields; 21 are registered "families" (the 21 = `ALL_FAMILIES` = `LOADED_FAMILIES`; `minted`, `stopped_at`,
`operator_completed_at` ride along with their family or are constant). `minted` is always `True` when loaded;
`ChunkFacts.or_default(None)` = `ChunkFacts(minted=True)`.

| Field(s)                                      | Family (registry name) | Table(s)                                                                                                                                                                        | In STATUS | In TICK | Concept                            |
| --------------------------------------------- | ---------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------- | ------- | ---------------------------------- |
| `promoted` (bool)                             | `promoted`             | `chunk_promoted`, `chunk_demoted` (promoted iff newest promote later than newest demote)                                                                                        | yes       | yes     | lifecycle                          |
| `stopped`, `stopped_at`                       | `stopped`              | `chunk_stopped`                                                                                                                                                                 | yes       | yes     | lifecycle                          |
| `operator_completed`, `operator_completed_at` | `operator_completed`   | `chunk_completed`                                                                                                                                                               | yes       | yes     | lifecycle                          |
| `delivery_landed` (bool)                      | `delivery_landed`      | `delivery_landed`                                                                                                                                                               | no        | no      | delivery                           |
| `landed_repos` (frozenset[str])               | `landed_repos`         | `delivery_repo_landed`                                                                                                                                                          | no        | no      | delivery                           |
| `escalations`                                 | `escalations`          | `escalations`                                                                                                                                                                   | yes       | yes     | asks                               |
| `leases`                                      | `leases`               | `lease_facts`                                                                                                                                                                   | yes       | yes     | leases/epochs                      |
| `epoch_owners`                                | `epoch_owners`         | `epoch_owners`                                                                                                                                                                  | **no**    | yes     | leases/epochs                      |
| `transitions`                                 | `transitions`          | `transitions`                                                                                                                                                                   | yes       | yes     | movement                           |
| `migrations`                                  | `migrations`           | `chunk_migrations`                                                                                                                                                              | yes       | yes     | movement                           |
| `restarts`                                    | `restarts`             | `chunk_restarts`                                                                                                                                                                | yes       | yes     | movement (+ epoch)                 |
| `requeues`                                    | `requeues`             | `requeues`                                                                                                                                                                      | yes       | yes     | movement/asks (closes escalations) |
| `routes_created`                              | `routes_created`       | `route_created`                                                                                                                                                                 | yes       | yes     | routes                             |
| `routes_released`                             | `routes_released`      | `route_released`                                                                                                                                                                | yes       | yes     | routes                             |
| `route_tokens_minted`                         | `route_tokens_minted`  | `route_token_minted`                                                                                                                                                            | no        | no      | routes                             |
| `questions`                                   | `questions`            | `questions`, `question_answers` (answered flag resolved at load)                                                                                                                | yes       | yes     | asks                               |
| `decisions`                                   | `decisions`            | `decisions`, `decision_resolutions` (+ `chunk_restarts.decision_id` supersession; `closed`/`escalated` flags resolved at load via `chunk_decisions_store.decision_closure_ids`) | yes       | yes     | asks                               |
| `pauses`                                      | `pauses`               | `chunk_pause_facts`                                                                                                                                                             | yes       | yes     | lifecycle                          |
| `usage`                                       | `usage`                | `usage_facts`                                                                                                                                                                   | no        | **yes** | spend                              |
| `bounces`                                     | `bounces`              | `chunk_bounces`                                                                                                                                                                 | no        | no      | bounces                            |
| `hub_node_polls`                              | `hub_node_polls`       | `hub_node_poll`                                                                                                                                                                 | no        | no      | delivery (hub node)                |

Counts: 21 FACTS families; STATUS = 14; TICK = 16 (STATUS + `usage` + `epoch_owners`); MOVEMENT = 3. Non-status families
(7) = `delivery_landed`, `landed_repos`, `epoch_owners`, `route_tokens_minted`, `usage`, `bounces`, `hub_node_polls`.

Chunk-keyed tables in the registry with NO `ChunkFacts` family (family `None`, used only by other projections):
`chunk_work_refs`, `chunk_dependencies`, `flow_submissions` (TRACE/LIFE), `chunk_grouped`, `chunk_deleted` (EVENTS,
ephemeral). Event/value types per family live in model.py: `TransitionFact`, `MigrationFact`, `RestartFact`,
`RequeueFact`, `EscalationFact`, `QuestionFact`, `DecisionFact`, `PauseFact`, `LeaseFact`, `EpochOwnerFact`,
`RouteCreatedFact`, `RouteReleasedFact`, `RouteTokenMintedFact`, `UsageFact`, `BounceFact`, `HubNodePollFact`.

### 2b. Rows are denormalised at load

`QuestionFact.answered`, `DecisionFact.resolved/closed/escalated` are computed by the loader (extra reads of
`question_answers`, `decision_resolutions`, `chunk_restarts`, decision-closure ids) so the domain methods stay pure.
Executors (hub vs runner node) are resolved at load from `graph_nodes` (movement facts carry `to_node_executor`).

### 2c. Methods, grouped by concept, with families read (following helpers)

Abbreviations: T=transitions, Mg=migrations, Rs=restarts, Rq=requeues, Esc=escalations, L=leases, EO=epoch_owners,
Q=questions, D=decisions, P=pauses, Pr=promoted, St=stopped, Oc=operator_completed, RC/RR=routes_created/released,
U=usage, B=bounces, HP=hub_node_polls, DL=delivery_landed, LR=landed_repos, RT=route_tokens_minted. "Movement" = {T, Mg,
Rs} via `latest_movement`.

#### Status / lifecycle

| Method                                            | Reads                                                                                                               |
| ------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------- |
| `status()` -> `_status_with(paused=_is_paused())` | the 14 STATUS families (ladder below)                                                                               |
| `status_if_paused()`                              | `admits(PAUSE)` (-> status) + `_status_with(paused=True)`; same 14                                                  |
| `admits(verb)`                                    | `status()` via `verb_legal_from(verb, status)` and `CHUNK_VERB_LEGALITY` (verb x status table in model.py): same 14 |
| `is_ready_but_for_pause()`                        | `replace(self, pauses=[]).status()`: 14                                                                             |
| `terminal_verdict(facts)` (static)                | `facts.status() in TERMINAL_STATUSES`: 14                                                                           |
| `started_at()`                                    | L                                                                                                                   |
| `completed_at()`                                  | St, Oc, T, Mg, Rs (mirrors status branch order)                                                                     |
| `finished_before(instant)`                        | `status()` + `completed_at()`                                                                                       |
| `newest_transition_is_terminal()`                 | Movement (kind must be TRANSITION and node == `RESERVED_TERMINAL`)                                                  |
| `_operator_completion_outranks_stop()`            | St, Oc                                                                                                              |
| `open_pause()`                                    | P (newest wins)                                                                                                     |

#### Movement / graph progress

| Method                                            | Reads                                                              |
| ------------------------------------------------- | ------------------------------------------------------------------ |
| `newest_transition`, `transition_history`         | T                                                                  |
| `newest_migration`                                | Mg                                                                 |
| `newest_restart`, `restart_history`               | Rs                                                                 |
| `latest_movement(as_of=None)`                     | T, Mg, Rs (ranked by `MovementKind.order_key`)                     |
| `current_node_id()`                               | Movement                                                           |
| `current_node(graph)`                             | Movement (+ graph)                                                 |
| `arrival_epoch_at(node_id)`                       | T, Mg, Rs                                                          |
| `hub_advance_node(graph)`                         | Movement + `status()` (14) via `verb_legal_from(HUB_ADVANCE, ...)` |
| `awaits_exit_from(node, epoch)`                   | T, Mg + `latest_epoch()` (L, Rs, EO)                               |
| `visit_is_current(node_id, epoch)`                | Movement + `latest_epoch()` (L, Rs, EO)                            |
| `delivering_at(node_id, epoch)`                   | `status()` (14) + `visit_is_current` (adds EO)                     |
| `accepted_transition_target(from_node_id, epoch)` | T                                                                  |
| `transition_graph_off_pin(pin)`                   | T                                                                  |
| `entered_by_restart()`                            | Movement (kind == RESTART)                                         |
| `restarted_past(epoch)`                           | Rs                                                                 |
| `_latest_movement_enters_hub_node()`              | Movement (executor)                                                |

(Graph progress in the view layer is NOT a ChunkFacts method: `ChunkView._graph_progress` reads `facts.transitions` and
`facts.migrations` and calls `node_progress` in `src/blizzard/hub/domain/graph/progress.py`.)

#### Asks: questions / decisions / escalations

| Method                                                | Reads                                                                                                            |
| ----------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| `open_escalation()` (via `open_escalation_of`)        | Esc, L (mints), Rq, Rs, + `completed_at()` (St, Oc, T, Mg, Rs). Closure by supersession, never a resolution fact |
| `open_escalation_at(epoch)`, `_has_open_escalation()` | `open_escalation()`                                                                                              |
| `escalated_at(epoch)`                                 | Esc                                                                                                              |
| `open_questions()`                                    | Q                                                                                                                |
| `open_questions_at(epoch)`                            | Q                                                                                                                |
| `open_decision()`, `has_open_decision()`              | D (resolved flag)                                                                                                |
| `unclosed_decision()`, `live_gate()`                  | D                                                                                                                |
| `visit_decisions(node_id)`                            | D + `latest_movement` + `arrival_epoch_at` (T, Mg, Rs)                                                           |
| `requeue_reopens_gate(node_id)`                       | `visit_decisions` (D, T, Mg, Rs)                                                                                 |
| `decided_at(node_id, epoch)`                          | D                                                                                                                |
| `vacated_decision_ids()`                              | D                                                                                                                |
| `current_visit_decision()`                            | D + `current_node_id` (T, Mg, Rs)                                                                                |
| `_is_waiting_on_human()`                              | Q, D                                                                                                             |

#### Delivery / landing / PRs

| Method                                                                                  | Reads                                                |
| --------------------------------------------------------------------------------------- | ---------------------------------------------------- |
| `has_landed_repos(artifacts)`, `landed_with(repo_names)`                                | DL, LR (+ caller's `merged/<repo>` marker artifacts) |
| `hub_node_poll_history(node_id, epoch)`, `hub_node_pending_since`, `hub_node_pending()` | HP (`hub_node_pending` also newest transition: T)    |

PRs are NOT in `ChunkFacts`. PR markers and landing markers are artifacts (`chunk_artifacts`), assembled by
`DeliveryRead.of(facts, DeliverySources, ...)` (see section 4); `ChunkFacts` contributes only `landed_with`.

#### Bounces

| Method                                    | Reads |
| ----------------------------------------- | ----- |
| `bounce_count()`, `bounces_over_cap(cap)` | B     |

#### Usage / cost

| Method                                         | Reads                           |
| ---------------------------------------------- | ------------------------------- |
| `usage_total()` -> `UsageTotal.of(self.usage)` | U (unfenced by epoch by design) |

#### Leases / routes / epochs

| Method                                         | Reads                                                            |
| ---------------------------------------------- | ---------------------------------------------------------------- |
| `latest_epoch()`                               | L, Rs, EO (max of all three)                                     |
| `epoch_floor()`                                | `latest_epoch()`                                                 |
| `routes` (property) -> `RouteHistory.of(self)` | RC, RR, RT; `.newest` reads only RC, RR; `.newest_token` also RT |
| `_has_live_route()`                            | RC, RR                                                           |

**Timeline / trace**: no `ChunkFacts` method. Trace/egress/timeline use separate types (`StepFacts`, env-timeline rows).
**Other**: `or_default(facts)` (static).

Totals: 53 public members (49 instance methods, 1 property `routes`, 2 statics `or_default` and `terminal_verdict`; my
tally) and 7 private helpers (`_status_with`, `_is_paused`, `_is_waiting_on_human`, `_has_open_escalation`,
`_has_live_route`, `_latest_movement_enters_hub_node`, `_operator_completion_outranks_stop`).

### 2d. `status()` precedence ladder and what each rung reads (first match wins)

| # | Rung (result)      | Condition                                                 | Families read                                        |
| - | ------------------ | --------------------------------------------------------- | ---------------------------------------------------- |
| 1 | `STOPPED`          | `stopped` and not `_operator_completion_outranks_stop()`  | St, Oc                                               |
| 2 | `DONE`             | `operator_completed` or `newest_transition_is_terminal()` | Oc; T, Mg, Rs (via `latest_movement`)                |
| 3 | `NEEDS_HUMAN`      | `open_escalation()`                                       | Esc, L, Rq, Rs, + `completed_at` (St, Oc, T, Mg, Rs) |
| 4 | `WAITING_ON_HUMAN` | `open_questions()` or `has_open_decision()`               | Q, D                                                 |
| 5 | `PAUSED`           | newest pause fact is paused                               | P                                                    |
| 6 | `NOT_READY`        | not `promoted` and no live route                          | Pr, RC, RR                                           |
| 7 | `DELIVERING`       | newest movement enters a hub-executed node                | T, Mg, Rs (+executor)                                |
| 8 | `RUNNING`          | live route (`routes.newest`)                              | RC, RR                                               |
| 9 | `READY`            | otherwise                                                 | -                                                    |

Union = {St, Oc, T, Mg, Rs, Esc, L, Rq, Q, D, P, Pr, RC, RR} = the 14 `STATUS_FAMILIES`. Not read by any rung: DL, LR,
RT, EO, U, B, HP. Note the ladder is wide: rung 3 alone pulls in leases, requeues and (via `completed_at`) the movement
families; rung 2 pulls all three movement families.

Tick variant: `TICK_STATUS_FAMILIES = STATUS_FAMILIES | {usage, epoch_owners}`. Reader:
`src/blizzard/hub/api/chunk_statuses.py` `chunk_statuses()` building `ChunkStatusView` (`src/blizzard/wire/chunk.py`):
`facts.usage_total()` -> `cost` (U) and `facts.latest_epoch()` -> `latest_epoch` (EO; L/Rs already in STATUS). It also
calls `status()`, `open_pause()`, `restart_history()`, `current_visit_decision()`. Because `store.status_facts_for` is
the ONE narrowed method all status-only callers use, they all load `usage` and `epoch_owners` too, whether or not they
need them (callers: see 6).

## 3. Narrowed loads

Registry `Projection` enum (`fact_families.py`), 6 values: `FACTS`, `STATUS`, `TRACE`, `CLOSING`, `EVENTS`, `TIMELINE`.
Each registry entry lists the projections that carry its table; `families(p)` = family names, `tables(p)` = tables.

| Name                   | Defined                                                           | Value                                                                                    | Used by                                                                                                                                                               |
| ---------------------- | ----------------------------------------------------------------- | ---------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ALL_FAMILIES`         | `chunk_fact_loading.py`                                           | `families(FACTS)`, 21                                                                    | `load_facts`, `load_facts_for`, `load_all_facts`, `facts_of`                                                                                                          |
| `LOADED_FAMILIES`      | same                                                              | hand-written 21-name set of the mappers `_load_batch` has                                | test only                                                                                                                                                             |
| `STATUS_FAMILIES`      | same                                                              | `families(STATUS)`, 14                                                                   | `load_live_statuses`, `status_counts`/`done_since_count` candidate loads (`chunk_facts_store.py`), `urgency_chunks_store.py`, `status_family_tables()` (change probe) |
| `MOVEMENT_FAMILIES`    | same                                                              | **hand-written** `{transitions, migrations, restarts}`, 3; NOT derived from the registry | `movement_facts_for` only                                                                                                                                             |
| `TICK_STATUS_FAMILIES` | same                                                              | `STATUS_FAMILIES` plus `usage` and `epoch_owners`, 16; hand-augmented                    | `status_facts_for`, `status_facts_on`                                                                                                                                 |
| `status_facts_for`     | port `ports/facts.py`; impl `store/internal/chunk_facts_store.py` | `load_chunk_facts(conn, ids, families=TICK_STATUS_FAMILIES)`                             | see section 6                                                                                                                                                         |
| `movement_facts_for`   | same                                                              | `families=MOVEMENT_FAMILIES`                                                             | `api/queue.py`, `domain/observability/analytics/derivation.py`                                                                                                        |

Mechanics: `load_chunk_facts(conn, chunk_ids, *, families=None)` gates each family's query with `"x" in families`;
unrequested families keep the dataclass default (`[]`, `False`, `None`, `frozenset()`). Every load, wide or narrowed,
returns `dict[str, ChunkFacts]` (same type, `minted=True`). Unknown/ephemeral ids are dropped. The ports' docstrings
(`ports/facts.py`) say "every other family is left empty" for `movement_facts_for`.

Guards and tests that pin the sets:

- `tests/unit/hub/store/internal/test_fact_families.py`: every chunk-keyed table is registered or excluded (never both);
  names are real tables; each table registered once; `LOADED_FAMILIES == families(FACTS) == ALL_FAMILIES`; `STATUS`,
  `TICK`, `MOVEMENT` are subsets of `ALL_FAMILIES`; TRACE/EVENTS/TIMELINE reader maps equal the registry's table sets
  (`corpus_rows.TRACE_READERS`, `chunk_events_store.EVENT_SOURCES`, `env_timeline_store.TIMELINE_READERS`); closing
  candidates all have a `fact_time`.
- `tests/component/hub/store/internal/test_chunk_facts_store_load_all_facts.py::test_status_is_insensitive_to_every_non_status_family`:
  the "equivalence test". It asserts `ALL_FAMILIES - STATUS_FAMILIES == {the 7 non-status families}` and that `status()`
  is unchanged when those 7 are populated "loudly". This pins ONE direction (status does not read the 7). It does not
  assert that each of the 14 is actually read (an over-wide STATUS set would pass), and nothing pins `MOVEMENT_FAMILIES`
  or the TICK extras against the methods that read them (only the subset test). Also in that file: `load_live_statuses`
  equals the non-terminal statuses of `load_all_facts`, and a query-count-independent-of-fleet-size test.
- No test type-checks a narrowed `ChunkFacts` against the methods called on it: calling e.g. `usage_total()` on a
  `movement_facts_for` result silently returns zero.
- Rules: `bzh:bulk-reconstitution` (a narrowed read "names that set at the seam so a caller can check its own reaches
  against it") and `bzh:fact-families-declared` (below).

## 4. Other chunk-shaped read/domain types

| Type                                                                                                                                  | File                                                                            | What / consumes                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| ------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `StepFacts`                                                                                                                           | `src/blizzard/hub/domain/observability/tracing/facts.py`                        | Trace/egress read model, separate from `ChunkFacts`: tuples of `Traced*` rows (lease_facts, epoch_owners, transitions, migrations, restarts, escalations, decisions + resolutions, requeues, route_released, chunk_stopped/completed, questions, pauses, hub_turns, hub_polls, bounces, routes_created, promotions/demotions, prerequisites_met, `usage` as `UsageFact`), plus graphs, work_refs/sources, runner names, tenant/project. Loaded via the registry's TRACE projection (`corpus_rows.TRACE_READERS`). |
| `ChunkSummary` (wire)                                                                                                                 | `src/blizzard/wire/chunk.py`                                                    | Fleet-list row. Produced by `ChunkView.summary()`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| `ChunkDetail` (wire)                                                                                                                  | same                                                                            | Full chunk page. Produced by `render_chunk_detail(ChunkDetailInputs)` in `src/blizzard/hub/api/chunk_detail.py`, loaded by `ChunkDetailLoader` (uses `facts_of`).                                                                                                                                                                                                                                                                                                                                                 |
| `ChunkStatusView` (wire)                                                                                                              | same                                                                            | Slim runner-tick row; `chunk_statuses()` in `api/chunk_statuses.py` over `status_facts_for` (TICK families).                                                                                                                                                                                                                                                                                                                                                                                                      |
| `ChunkViewAssembler`                                                                                                                  | `src/blizzard/hub/api/chunk_views.py`                                           | Holds the read ports; `view(chunk, facts=None)` builds one `ChunkView`, `page(chunks, facts, names)` builds a page with bulk reads (routes, dependency edges, off-page statuses via `status_facts_for`, graphs, delivery sources, repo configs, commit links, live holders, runner names, urgencies, projects, sources, flow places, submissions for bounced chunks). Consumes `Chunk` + `Mapping[str, ChunkFacts]`.                                                                                              |
| `ChunkView`                                                                                                                           | same                                                                            | Frozen: assembler + `Chunk` + `ChunkFacts` + optional injected reads. `summary()` reads: `status()`, `completed_at()` (St, Oc, T, Mg, Rs), `usage_total()` (U), `bounce_count()`+`facts.bounces` (B), `is_promotable` (`domain/operations/promote.py`, uses `promoted`+`admits`), `current_node_id()`, `_graph_progress` (T, Mg), `DeliveryRead.of(facts,...)` (DL, LR via `landed_with`). So the summary needs the full set; there is no narrowed "summary" load (the list page uses `load_facts_for`).          |
| `ChunkHistoryView`                                                                                                                    | same                                                                            | Renders `transition_history()`, `restart_history()`, requeues, migrations (T, Rs, Rq, Mg).                                                                                                                                                                                                                                                                                                                                                                                                                        |
| `ChunkFrameState` / `ChunkFrameLoader`                                                                                                | `src/blizzard/hub/api/chunk_frames.py`                                          | DTO of post-write `facts` (full `load_facts`), `chunk`, `graph`, `from_graph`, `route`, `runner_name`, `released_by`, `graphs`. Loader also exposes `status_facts_for`. Feeds `ChunkChange.of(chunk, graph, facts, ...)` (model.py): `status()`, `current_node_id()`, `newest_transition()`, `transition_graph_off_pin()`. Chunk-events snapshot (`api/chunk_events.py`) uses `status_facts_for`.                                                                                                                 |
| `ChunkChange`                                                                                                                         | model.py                                                                        | `chunk-changed` frame content, derived from `Chunk`, `Graph`, `ChunkFacts`.                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| Live holder reads (`LiveHolderReads`, `OpenEscalationReads`)                                                                          | `src/blizzard/hub/domain/chunk/live_reads.py`                                   | Compose raw-row ports (`IReadChunkWorkRefsRepository.holder_candidates`, `IReadChunkEscalationsRepository.escalation_candidates`) with `status_facts_for`; verdict in domain (`resolve_live_holders`, `open_escalations` -> `facts.open_escalation()`). `live_holders_with_facts` returns the status facts it read so callers reuse them.                                                                                                                                                                         |
| `UsageTotal`                                                                                                                          | model.py                                                                        | Wire-neutral total. `of(rows)` sums `UsageAmounts` rows (used by `ChunkFacts.usage_total`, tracing `chunk_spans`/`summary`, `env_timeline`). `of_grouped_sums(...)` applies the same lower-bound/PARTIAL contract to SQL-grouped sums (used by `chunk_usage_store.py`, `analytics_operational_store.py`; port `ports/usage.py::usage_total_since`). Declared "the one canonical owner of the cost contract".                                                                                                      |
| `UsageFact` / `UsageAmounts`                                                                                                          | model.py                                                                        | row / protocol for `of`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| `RouteHistory`                                                                                                                        | model.py                                                                        | Route liveness over `ChunkFacts` route families.                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| `LandedRepos`                                                                                                                         | model.py                                                                        | `merged/<repo>` marker artifacts -> repo names + shas.                                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| `DeliveryRead`                                                                                                                        | `src/blizzard/hub/domain/chunk/delivery_read.py`                                | PRs / landed repos / awaiting-external-merge, from `ChunkFacts` + `DeliverySources` (artifact rows: markers, pr_markers, legacy_landed) + declarations + commit links. `DeliveryTrace`, `TraceLanding`, `LandingFact` siblings. PR marker codec in `pr_markers.py`.                                                                                                                                                                                                                                               |
| `DependencyEdge`, `derive_blocked_prerequisites`, `BlockedMarking`, `derive_chunk_neighborhood`, `ChunkNeighbor`, `ChunkNeighborhood` | `src/blizzard/hub/domain/chunk/dependencies.py` (+`DependencyEdge` in model.py) | Take standing edges + `Mapping[str, ChunkStatus]` — statuses, not `ChunkFacts` ("never folded into ChunkFacts", `bzh:facts-not-status`). Callers get statuses from `status()` of narrowed loads.                                                                                                                                                                                                                                                                                                                  |
| `node_progress`, `NodeVisit`                                                                                                          | `src/blizzard/hub/domain/graph/progress.py`                                     | Graph progress from a `Graph` + visits (built from facts' transitions/migrations by `ChunkView`).                                                                                                                                                                                                                                                                                                                                                                                                                 |
| `GateDecision`, `NodeQuestion`                                                                                                        | model.py                                                                        | Stored-record style objects from `IReadChunkDecisionsRepository` / `IReadChunkQuestionsRepository` (separate from `DecisionFact`/`QuestionFact`); carry resolve/answer legality.                                                                                                                                                                                                                                                                                                                                  |
| `EscalationOpen`, `EventFeed`, `ActivityFeed`, `OperationalEvent`                                                                     | model.py                                                                        | Event-feed types; the feed projects open escalations as `needs-human`.                                                                                                                                                                                                                                                                                                                                                                                                                                            |
| `FleetSummary`                                                                                                                        | model.py                                                                        | `FleetSummary.of(statuses)`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| `ChunkVerb`, `CHUNK_VERB_LEGALITY`, `holds_claim`, `holds_work_refs`, `PRE_CLAIM_STATUSES`                                            | model.py                                                                        | Verb x status legality; every write verb asks `facts.admits(verb)`.                                                                                                                                                                                                                                                                                                                                                                                                                                               |

## 5. Ports (`src/blizzard/hub/domain/chunk/ports/`)

Convention: `IReadChunk<X>Repository` + `IWriteChunk<X>Repository(Read..)` per concept; there is no write half for
facts.

Methods returning `ChunkFacts` or `Chunk`:

| Port                                       | Method                                                                                                                                                                                                | Returns                                                          |
| ------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------- |
| `IReadChunkFactsRepository` (`facts.py`)   | `load_facts(chunk_id, *, transaction)`                                                                                                                                                                | `ChunkFacts                                                      |
|                                            | `facts_of(chunk, *, transaction)`                                                                                                                                                                     | `ChunkFacts                                                      |
|                                            | `load_all_facts()`                                                                                                                                                                                    | `dict[str, ChunkFacts]` (all non-ephemeral chunks, all families) |
|                                            | `load_facts_for(chunk_ids, *, transaction)`                                                                                                                                                           | `dict[str, ChunkFacts]` (wide plural)                            |
|                                            | `movement_facts_for(chunk_ids)`                                                                                                                                                                       | `dict[str, ChunkFacts]` (MOVEMENT_FAMILIES only)                 |
|                                            | `status_facts_for(chunk_ids, *, transaction)`                                                                                                                                                         | `dict[str, ChunkFacts]` (TICK_STATUS_FAMILIES only)              |
|                                            | non-facts-returning (derived values): `restarted_past(chunk_id, epoch)` bool, `load_live_statuses` -> `dict[str, ChunkStatus]`, `status_counts` -> `dict[ChunkStatus,int]`, `done_since_count` -> int |                                                                  |
| `IReadChunkRecordRepository` (`record.py`) | `get`, `get_many`                                                                                                                                                                                     | `Chunk                                                           |
|                                            | `list_ready`, `list_not_ready`, `list_all`, `list_page` (`ChunkPage.chunks: list[Chunk]`)                                                                                                             | `list[Chunk]`                                                    |
|                                            | `exists`, `graph_id_of_many`, `queue_keys`, `pinned_to_actionless_hub_nodes`, `newest_done`                                                                                                           | non-Chunk                                                        |
| `IWriteChunkRecordRepository`              | `mint(chunk)`, `set_graph`, `set_urgency`, `set_environments_wanted`, `set_defaults`, `set_intended_migration`, `record_deleted`                                                                      | take `Chunk` or ids; return None/int                             |

The concept ports already split by the proposal's concepts at the write/raw-row level (none return `ChunkFacts`):
`lifecycle.py` (record_pause/stop/completion; `is_ephemeral`), `movement.py`
(record_transition/migration/restart/requeue; `accepted_transition_target`, `accepted_migration`), `questions.py`
(`NodeQuestion`), `decisions.py` (`GateDecision`, `LiveDecisionStatus`, `resolved_choices`, `list_open_decisions`),
`escalations.py` (record_escalation/bounce/bounce_escalation; `escalation_candidates`; also
`open_escalations(candidates, facts)` pure function), `delivery.py` (close intents/closures/attempts, `landing_facts`,
`count_landed_since*`, `record_delivery_landed`, `finalize_delivery`), `artifacts.py` (`load_artifacts*`,
`delivery_sources_for`, `record_hub_artifact`, `record_landing`), `usage.py` (`usage_total_since` -> `UsageTotal`,
`record_usage`), `route.py`, `queue.py`, `dependencies.py`, `hub_exec.py` (`record_hub_step_transition`,
`record_hub_node_poll`), `work_refs.py`, `work_sources.py`, `events.py`, `flow_submissions.py`, `commit_links.py`,
`fence.py` (epoch admission value types, `EpochOwner`, `Claimant`, `MintAdmission`). Total: 15+ concept ports
(read+write pairs) plus the read-only facts port.

## 6. Write paths and callers that take `ChunkFacts`

Pattern: a domain service opens a unit, loads facts under the chunk lock (`load_facts(..., transaction=locked)`),
decides on `facts.status()` / `facts.admits(verb)` / movement queries, then writes through the concept write port with a
fence (`bzh:write-reestablishes-read`; `ChunkFacts.terminal_verdict(locked)` is the verdict a fenced write is handed).

| Module (`src/blizzard/hub/...`)                                                                                                            | Uses                                                                                                                                                                                                |
| ------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `domain/operations/{pause,stop,promote,demote,restart,delete,edit,complete}.py`                                                            | `admits(ChunkVerb.X)`; refusal carries `status()`; `promote.is_promotable`/`promotion_writes`; `demote` also `is_ready_but_for_pause`; `edit` also `current_node_id`; `complete` `status() is DONE` |
| `domain/operations/queue.py`, `promote.py` (`withheld_by_pause` over `status_facts_for`)                                                   | statuses, pauses                                                                                                                                                                                    |
| `domain/execution/claim.py`                                                                                                                | `status()`; dependency `edge.met_by(facts.status())`; `latest_epoch`/fence                                                                                                                          |
| `domain/execution/release.py`                                                                                                              | `status()`, `admits(RELEASE)`                                                                                                                                                                       |
| `domain/execution/apply.py`, `decisions.py`, `gate_arrival.py`                                                                             | `ChunkFacts.terminal_verdict(locked)`; decisions: `require_resolvable(chunk_status=facts.status())`, `admits(REQUEUE)`, visit decisions                                                             |
| `domain/execution/questions.py`                                                                                                            | `current.require_answerable(facts.status())`                                                                                                                                                        |
| `domain/execution/envelope.py`                                                                                                             | `facts.current_node(graph)` guarded by `admits(READ_ENVELOPE)`                                                                                                                                      |
| `domain/execution/fleet.py`                                                                                                                | `status_facts_for` of route holders -> `held_routes(...)`                                                                                                                                           |
| `domain/delivery/flows.py`, `reconcile.py`                                                                                                 | `status()`, `delivering_at`                                                                                                                                                                         |
| `domain/chunk/dependencies.py`                                                                                                             | `decide_declare`: `admits(DECLARE_DEPENDENCY)`; `DependencyService` loads `load_facts` of dependent                                                                                                 |
| `domain/chunk/terminal.py`                                                                                                                 | `terminal_under_lock`: `status_facts_for([id])` + `terminal_verdict`                                                                                                                                |
| `domain/chunk/live_reads.py`, `ports/work_refs.py`                                                                                         | `status_facts_for` -> live holder resolution                                                                                                                                                        |
| `domain/cadence/errands.py`, `domain/garden/runs/history.py`                                                                               | `status()`, `started_at()`, `completed_at()`                                                                                                                                                        |
| `api/chunk_views.py`, `chunk_detail.py`, `chunk_statuses.py`, `chunk_frames.py`, `chunk_events.py`, `queue.py`, `fleet.py`, `urgencies.py` | read side: statuses and views (see section 4)                                                                                                                                                       |

`status_facts_for` callers: `api/chunk_views.py` (off-page prerequisite statuses), `api/queue.py`,
`api/chunk_statuses.py`, `api/chunk_events.py` (via `chunk_frames`), `domain/chunk/live_reads.py`,
`domain/chunk/terminal.py`, `domain/execution/fleet.py` (two sites), `domain/operations/promote.py`. Each reads
`status()` or a pause; only `chunk_statuses` needs `usage`/`epoch_owners`.

## 7. Runner-side precedent

The runner holds no chunk entity, so it names the facts a rule reads as a typed scope, resolved at the edge
(`bzh:domain-takes-objects`). Example: `TakeoverOpenScope` in `src/blizzard/runner/lifecycle/takeover.py` (frozen
`@domain_model`): fields `chunk_id`, `open_takeover`, `bindings`, `active_lease`, `latest_lease_with_session`,
`latest_epoch`, `requeue_pending`, `active_parked`, `submission_pending`, `workspace_id`, `binding_ids`. Its docstring:
"names exactly the facts the rule's refusals and reference-lease derivation read from `chunk_id`". Sibling
`TakeoverCloseScope` ("the chunk-keyed fact `TakeoverService.close` reads"). The scopes are built in
`src/blizzard/runner/api/chunk_scope.py` and `src/blizzard/runner/store/internal/takeover_store.py`; store port methods
like `takeover_scope_current(scope, unit=...)` revalidate the scope under the identity lock (the runner analogue of
write-reestablishes-read). Contrast with the hub, which has one fat `ChunkFacts` and narrows by load-time family set
rather than by type.

## 8. Rules (the `blizzard-context` conventions harness)

| Id                             | File (under `architecture/`)       | Rule statement                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               |
| ------------------------------ | ---------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `bzh:facts-not-status`         | `system-shape/store-facts.md`      | "Both daemons' stores hold only durable facts — things that definitely happened at a definite time — and a chunk's status is always derived by query from those facts, never written as a column."                                                                                                                                                                                                                                                                                                                                                                                                           |
| `bzh:fact-families-declared`   | `system-shape/store-facts.md`      | "A chunk's fact families are declared once, in one adapter-internal registry (`.../hub/store/internal/fact_families.py`), and every projection over them — the `ChunkFacts` load, the status probe, the `StepFacts` trace and egress reads, the closing candidates, the event projection, and the env timeline — narrows that registry rather than listing tables of its own." Detect: `test_fact_families.py`.                                                                                                                                                                                              |
| `bzh:bulk-reconstitution`      | `read-cost.md`                     | "A read seam that reconstitutes domain objects declares a plural counterpart keyed by a caller-supplied id set beside its singular getter, and a caller holding a set of ids calls that counterpart once instead of the singular form per id. Every plural answers in a bounded number of queries per id batch and drops an id that does not resolve rather than raising. A wide plural returns exactly what calling the singular form for each id would; a narrowed one returns that restricted to the families it reads, and names that set at the seam so a caller can check its own reaches against it." |
| `bzh:domain-takes-objects`     | `repository-access.md`             | "Domain operations receive already-loaded, typed domain objects, never raw identifiers; resolving an identifier to its object is an edge concern, done before the domain is invoked."                                                                                                                                                                                                                                                                                                                                                                                                                        |
| `bzh:write-reestablishes-read` | `system-shape/exclusive-writes.md` | "Make every hub write that acts on a domain decision re-establish, as it lands, the facts the decision read." (preference order: compare-and-set, decide inside the unit, ...)                                                                                                                                                                                                                                                                                                                                                                                                                               |

## 9. Observations that matter to a split (facts, not proposals)

- Spend, bounces, hub-node polls, route tokens, delivery-landed and landed-repos are already outside `status()`: 7
  families, all pinned by the one-directional insensitivity test. Spend (U) and bounces (B) are read by exactly:
  `usage_total`/`ChunkStatusView.cost`/`ChunkSummary.cost`/detail usage views and `bounce_count`/`bounce_views`.
- `usage_total()` and `latest_epoch()` are the only methods the tick needs beyond status, which is why TICK exists as a
  hand-augmented set.
- `MOVEMENT_FAMILIES` and `TICK_STATUS_FAMILIES` are hand-written in `chunk_fact_loading.py`, not registry projections;
  only `STATUS`/`FACTS` derive from `Projection`. `bzh:fact-families-declared` names six projections; these two narrowed
  sets are outside it.
- `status()`'s rung 3 (open escalation) reads movement families (via `completed_at`), leases, requeues; `admits`,
  `delivering_at`, `hub_advance_node`, `is_ready_but_for_pause`, `terminal_verdict` all inherit the 14-family reach.
- Dependency/blocked/neighborhood derivations already work off `ChunkStatus` maps, not `ChunkFacts`.
- Movement facts are the only cross-concept coupling of note: `visit_decisions`, `current_visit_decision`,
  `open_escalation` (via `completed_at`), `delivering_at`, `awaits_exit_from` and `hub_advance_node` all read movement
  and/or epoch families from asks/delivery methods.
- Unsure / not verified: exact count of `ChunkFacts` public members (I count 53 incl. 2 statics and 1 property); whether
  any callers beyond those listed read `load_facts_for` only for status; the `ChunkDetail` wire shape's full field list
  (not enumerated here).
