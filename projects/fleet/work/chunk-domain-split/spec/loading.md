# Loading the concepts

How the hub reads each concept's summary and full form, and how many statements each route issues. Paths are under
`blizzard/src/blizzard/`, read on `master` at `15d04ff1e`. Signatures and SQL are illustrative.

## System

| Module                                        | Holds                                                                       |
| --------------------------------------------- | --------------------------------------------------------------------------- |
| `hub/store/internal/fact_families.py`         | The registry, unchanged in role; each entry gains `concept` and `refers`    |
| `hub/store/internal/chunk_state_loading.py`   | The summary and visit queries, one function per concept, batched at 500 ids |
| `hub/store/internal/chunk_history_loading.py` | The full-form queries; today's `load_chunk_facts` mappers move here         |
| `hub/store/internal/chunk_state_store.py`     | `IReadChunkStates` and `IReadChunkHistories` adapters                       |
| `hub/domain/chunk/ports/state.py`             | The two read ports; replaces `ports/facts.py`                               |

## Domain

### The registry names concepts

```python
# hub/store/internal/fact_families.py                                        engineering:one-registry
class Concept(StrEnum):
    LIFECYCLE = "lifecycle"; MOVEMENT = "movement"; CLAIM = "claim"; ASKS = "asks"
    DELIVERY = "delivery"; BOUNCES = "bounces"; SPEND = "spend"

@dataclass(frozen=True)
class FactTable:
    ...                          # every field it has today
    concept: Concept | None      # None for a table no chunk concept reads, such as chunk_dependencies
    refers: tuple[str, ...] = () # key columns naming another concept's fact, such as transitions.decision_id

def concept_tables(concept: Concept) -> tuple[FactTable, ...]: ...
```

A concept loader reads its own tables, and another concept's table only through an `EXISTS` on a column that table
declares in `refers`. That is how Asks learns a decision was consumed or resolved: the closure and resolution relations
are recorded as key columns on Movement's tables, and `not_closed_clause` reads them the same way today.
`route_environments` joins the registry as a Claim entry with no key of its own, as `question_answers` is today.
`test_fact_families.py` checks that every entry with a `family` has a `concept`, and that no concept loader's statement
touches another concept's registry table except inside an `EXISTS` on its `refers` columns. Tables outside the registry,
such as `artifacts`, the flow tables, and `graph_nodes`, are not checked.

## Interfaces

### Ports

```python
# hub/domain/chunk/ports/state.py                                            engineering:typed-loads
class IReadChunkStates(Protocol):
    def state_of(self, chunk: Chunk, *, transaction: ReadTransaction | None = None) -> ChunkState | None: ...
    # None when the chunk was deleted or grouped since its record was read: under a lock it probes the two ephemeral
    # tables first (two statements), so a locked write still answers "unknown chunk" as it does today.
    def states_for(self, chunks: Sequence[Chunk], *, transaction: ReadTransaction | None = None
                   ) -> dict[str, ChunkState]: ...
    def cards_for(self, chunks: Sequence[Chunk], *, transaction: ReadTransaction | None = None
                  ) -> dict[str, ChunkCard]: ...
    def spend_for(self, chunks: Sequence[Chunk], *, transaction: ReadTransaction | None = None
                  ) -> dict[str, SpendSummary]: ...          # the runner tick's cost, one grouped statement
    def states_by_id(self, chunk_ids: Sequence[str], *, transaction: ReadTransaction | None = None
                     ) -> dict[str, ChunkState]: ...         # reads the chunk rows itself; for ids off the page
    def visit_at(self, chunk_id: str, *, node_id: str, epoch: int, transaction: ReadTransaction | None = None
                 ) -> VisitFacts: ...                         # four statements, keyed to (node_id, epoch)
    def live_statuses(self, *, transaction: ReadTransaction | None = None) -> dict[str, ChunkStatus]: ...
    def status_counts(self, *, project: ProjectId | None = None, done_since: datetime | None = None
                      ) -> StatusCounts: ...                  # one candidate read serves both counts
    # Both derive statuses from the four summaries loaded by id, with no chunk record: derive_status reads none.

class IReadChunkHistories(Protocol):
    def movement(self, chunk_id: str, *, transaction: ReadTransaction | None = None) -> MovementHistory: ...
    def asks(self, chunk_id: str, *, transaction: ReadTransaction | None = None) -> AsksHistory: ...
    def claim(self, chunk_id: str, *, transaction: ReadTransaction | None = None) -> ClaimHistory: ...
    def delivery(self, chunk_id: str, *, transaction: ReadTransaction | None = None) -> DeliveryHistory: ...
    def bounces(self, chunk_id: str, *, transaction: ReadTransaction | None = None) -> BouncesHistory: ...
    def spend(self, chunk_id: str, *, transaction: ReadTransaction | None = None) -> SpendHistory: ...
    def lifecycle(self, chunk_id: str, *, transaction: ReadTransaction | None = None) -> LifecycleHistory: ...
```

Every plural keeps `bzh:bulk-reconstitution`: one call per id set, a fixed number of statements per 500-id batch, and an
unknown or ephemeral id dropped. Methods taking `Chunk` reuse its graph pin and never re-read the chunk row. A history
method's chunk is known to exist; it is called after the record read in the same request or unit. `AsksHistory` is
loaded by today's question and decision store reads (`load_questions`, `decision_for_chunk`, `resolutions_for_chunk`)
and the escalation rows; only the Asks summary is new SQL.

### Summary queries

Each summary is one to six statements per batch. A query selects newest rows, counts, sums, or maxima, and filters on
key relations the registry declares; the domain decides what they mean (`engineering:counted-not-concluded`).
Newest-per-chunk uses a window function, portable across SQLite and Postgres (`bzh:sql-portable`). Each newest-row query
orders by the key named in [domain.md](./domain.md#summaries).

```sql
-- Movement: newest movement per chunk across the three tables, ordered as MovementKind.order_key orders:
-- (recorded_at, epoch, rank) with transition 0, migration 1, restart 2; the row id only breaks an exact tie.
SELECT * FROM (
  SELECT m.*, ROW_NUMBER() OVER (PARTITION BY chunk_id
                                 ORDER BY recorded_at DESC, epoch DESC, kind_rank DESC, row_id DESC) AS rn
  FROM (
    SELECT chunk_id, 0 AS kind_rank, CAST(transition_id AS TEXT) AS row_id, recorded_at, epoch, graph_id,
           to_node_id AS node_id                               -- every branch casts its row id to text
      FROM transitions WHERE tenant_id = :t AND chunk_id IN (:ids)
    UNION ALL SELECT ... 1 AS kind_rank ... FROM chunk_migrations ...
    UNION ALL SELECT ... 2 AS kind_rank ... FROM chunk_restarts ...
  ) m
) WHERE rn = 1;
-- the executor join to graph_nodes is a second statement per batch, as today.

-- Movement: the newest transition, with its executor; it outlives a later migration or restart for its readers
SELECT * FROM (SELECT t.*, n.executor, ROW_NUMBER() OVER (PARTITION BY t.chunk_id
                                                ORDER BY t.recorded_at DESC, t.epoch DESC, t.transition_id DESC) rn
               FROM transitions t LEFT JOIN graph_nodes n ON ... WHERE ...) WHERE rn = 1;

-- Movement: the newest exit from each node by a transition or a migration (graph progress)
SELECT * FROM (
  SELECT v.*, ROW_NUMBER() OVER (PARTITION BY chunk_id, from_node_id ORDER BY epoch DESC, recorded_at DESC) AS rn
  FROM (
    SELECT chunk_id, epoch, recorded_at, graph_id AS from_graph_id, from_node_id, graph_id AS to_graph_id, to_node_id
      FROM transitions WHERE ...
    UNION ALL
    SELECT chunk_id, epoch, recorded_at, from_graph_id, from_node_id, to_graph_id, landed_node_id
      FROM chunk_migrations WHERE ...
  ) v
) WHERE rn = 1;

-- Movement: the newest requeue, every operator restart oldest first
SELECT chunk_id, MAX(requeued_at) FROM requeues WHERE ... GROUP BY chunk_id;
SELECT chunk_id, epoch, to_node_id, recorded_at, decision_id FROM chunk_restarts WHERE ...
 ORDER BY chunk_id, recorded_at, epoch;

-- Claim: newest created route by (created_at, seq) with its runner and workspace, then its environments; newest
-- release by (released_at, seq), as RouteHistory orders. The domain decides liveness by comparing the two keys.
SELECT * FROM (SELECT c.*, ROW_NUMBER() OVER (PARTITION BY chunk_id ORDER BY created_at DESC, seq DESC) rn
               FROM route_created c WHERE ...) WHERE rn = 1;
SELECT route_id, environment_id FROM route_environments WHERE route_id IN (:newest_route_ids);
SELECT * FROM (SELECT r.*, ROW_NUMBER() OVER (PARTITION BY chunk_id ORDER BY released_at DESC, seq DESC) rn
               FROM route_released r WHERE ...) WHERE rn = 1;
-- newest token by (minted_at, seq) among tokens whose seq is at or above the newest route's seq. `seq` is the
-- chunk's one write counter shared by the route tables, so this compares counters, not instants.
SELECT * FROM (SELECT k.*, ROW_NUMBER() OVER (PARTITION BY k.chunk_id ORDER BY k.minted_at DESC, k.seq DESC) rn
               FROM route_token_minted k JOIN newest_route n USING (tenant_id, chunk_id)
               WHERE k.seq >= n.seq AND ...) WHERE rn = 1;
SELECT chunk_id, MIN(minted_at), MAX(minted_at), MAX(epoch) FROM lease_facts WHERE ... GROUP BY chunk_id;
SELECT chunk_id, MAX(epoch) FROM epoch_owners WHERE ... GROUP BY chunk_id;

-- Asks: newest escalation; open questions; the newest unresolved decision; every unconsumed decision
SELECT * FROM (SELECT e.*, ROW_NUMBER() OVER (PARTITION BY chunk_id ORDER BY recorded_at DESC, id DESC) rn
               FROM escalations e WHERE ...) WHERE rn = 1;
SELECT q.* FROM questions q
 WHERE NOT EXISTS (SELECT 1 FROM question_answers a WHERE a.question_id = q.question_id) AND ...;
SELECT * FROM (SELECT d.*, ROW_NUMBER() OVER (PARTITION BY chunk_id ORDER BY submitted_at DESC, decision_id DESC) rn
               FROM decisions d
               WHERE NOT EXISTS (SELECT 1 FROM decision_resolutions r WHERE r.decision_id = d.decision_id)
                 AND NOT EXISTS (SELECT 1 FROM chunk_restarts x WHERE x.decision_id = d.decision_id) AND ...)
 WHERE rn = 1;
SELECT d.*,
       EXISTS (SELECT 1 FROM escalations e WHERE e.decision_id = d.decision_id) AS escalated,
       (EXISTS (SELECT 1 FROM decision_resolutions r WHERE r.decision_id = d.decision_id)
        OR EXISTS (SELECT 1 FROM chunk_restarts x WHERE x.decision_id = d.decision_id)) AS resolved
  FROM decisions d WHERE <not_closed_clause over the four closure tables> AND ...;

-- Spend: grouped sums for UsageTotal.of_grouped_sums
SELECT chunk_id, SUM(input_tokens), SUM(output_tokens), SUM(cache_read_tokens), SUM(cache_create_tokens),
       SUM(cost_usd), SUM(estimated_cost_usd),
       COUNT(estimated_cost_usd), COUNT(*) - COUNT(cost_usd), COUNT(cost_usd),
       SUM(CASE WHEN cost_usd IS NULL AND estimated_cost_usd IS NULL THEN 1 ELSE 0 END)
  FROM usage_facts WHERE ... GROUP BY chunk_id;

-- Bounces: count and newest per chunk in one statement, then the newest bounce's withdrawn and rework submissions
SELECT * FROM (SELECT b.*, COUNT(*) OVER (PARTITION BY chunk_id) AS n,
                      ROW_NUMBER() OVER (PARTITION BY chunk_id ORDER BY recorded_at DESC, id DESC) rn
               FROM chunk_bounces b WHERE ...) WHERE rn = 1;
```

Lifecycle is five statements: the newest promotion and the newest demotion per chunk (today's two `_newest_instants`
reads, whose comparison moves to `LifecycleSummary.promoted()`), the newest pause fact by row id, the stop rows, and the
completion rows. Delivery is five: today's delivery-marker artifact read, keeping, for a chunk with a `no-code/` marker,
only the `git_commit` rows at each repo's newest epoch (the rows `GitCommits.of` keeps); the captured-targets read
behind `delivery_declarations_for`; the `delivery_repo_landed` read; the `delivery_landed` read; and the flow-place
read. Bounces is two: the count and newest bounce, and `submissions_of_chunks` for the newest bounce's withdrawn and
rework flags, as the board reads them today.

`CASE` appears only to count nulls for the cost contract. The `EXISTS` filters test key relations the registry declares.
No summary query compares an instant from one table with an instant from another.

### Statements per load

| Load                           | Statements per 500-id batch                                                      | Rows per chunk returned to the hub                                                                                        |
| ------------------------------ | -------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| `states_for` (four summaries)  | 21: Lifecycle 5, Movement 6, Claim 6, Asks 4                                     | constant, plus one per stop and completion, node left, restart, route environment, open question, and unconsumed decision |
| statuses by id (no records)    | 21: the same summaries                                                           | as above                                                                                                                  |
| `cards_for` (state plus three) | 29: `states_for`, Delivery 5, Bounces 2, Spend 1                                 | as above, plus one per landed repo, pull request, flow place, and newest-epoch commit of a no-code chunk                  |
| `states_by_id`                 | 25: `states_for` plus the chunk records (rows, two ephemeral probes, work refs)  | as above                                                                                                                  |
| `spend_for`                    | 1                                                                                | one                                                                                                                       |
| `visit_at`                     | 4: transitions out, migrations out with executor, decisions at key, polls at key | the rows at one `(node, epoch)`                                                                                           |
| one history                    | 1 to 5                                                                           | that concept's whole history                                                                                              |

### Read units per route

Every route opens one read unit and runs each loader in its row once, before rendering (`engineering:read-once`).

| Route                                     | Loads                                                                                                                                                    |
| ----------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `GET /api/chunks`                         | page records; `cards_for(page)`; holder candidates, then `states_by_id` only for holders off the page; off-page prerequisites in the same `states_by_id` |
| `GET /api/chunk-counts`                   | `status_counts`: settled counts in SQL, one candidate read, one `states_for`                                                                             |
| `GET /api/chunks/{id}/header`             | record; holder candidates; dependents; `states_by_id` over the chunk, its holder candidates, and its prerequisites; delivery and spend summaries         |
| `GET /api/chunks/{id}/{concept}`          | record; `state_of`; that concept's history. The artifact-history route reads no state: record and artifacts only                                         |
| `GET /api/fleet/chunk-statuses`           | records; `states_for`; `spend_for`; resolved choices                                                                                                     |
| `GET /api/fleet/chunks/{id}/envelope`     | record; `state_of`; latest artifacts                                                                                                                     |
| `POST /api/fleet/chunks/{id}/completions` | [worker.md](./worker.md#the-completion-write-path)                                                                                                       |

The live route and token are `ClaimSummary.live_route()` and `live_token()`, so no route reads the route tables a second
time; the completion's route-token check, `_exit_claimant`, and the frame read them off the state. The live-holder read
takes the states already loaded (`known=`), as the detail route does today, so a chunk that holds its own pointer is
never loaded twice.

### Statements per route

Each budget in `engineering:query-budgets` is the total below on the probe's fixture, plus 1 to 4 statements. The
unchanged statements are the research's measured counts
([reconstitution.md](../research/current-model/reconstitution.md), part 3.1); route, delivery, flow-place, decision, and
question reads that today sit outside the facts load fold into the summaries.

| Route                       | Unchanged statements                                                     | Loads after the split                                       | Total | Budget |
| --------------------------- | ------------------------------------------------------------------------ | ----------------------------------------------------------- | ----- | ------ |
| Board list                  | records 2, dependencies 1, catalog and config 19                         | `cards_for` 29, holder candidates 4                         | 55    | 58     |
| Lane counts                 | counts 2 or 3, candidates 1                                              | statuses by id 21                                           | 24–25 | 26     |
| Header                      | record 4, holder candidates 4, dependents 1, config 12                   | `states_by_id` 25, delivery 5, spend 1                      | 52    | 54     |
| Envelope                    | record 4, artifacts 1, config and runner auth 13                         | `state_of` 21                                               | 39    | 41     |
| Runner tick                 | records 4, resolved choices 1, config and runner auth 8                  | `states_for` 21, `spend_for` 1                              | 35    | 37     |
| Completion                  | record 4, apply writes and probes 14, frame 1, config and runner auth 15 | `state_of` 21 three times, locked probe 2, `visit_at` 4     | 103   | 107    |
| Completion arriving at gate | as above                                                                 | as above, plus `state_of` 21 and `visit_at` 4 after arrival | 128   | 132    |

The board's fixture holds every live holder on its page. A page whose holders or prerequisites sit off it adds one
`states_by_id`, 25 statements, whatever their number.

## Data

No fact table changes (`engineering:no-fact-schema-change`). Each newest-per-chunk query needs an index leading with
`(tenant_id, chunk_id)` and ending with its order columns. `transitions`, `chunk_migrations`, and `chunk_restarts` have
one on `recorded_at`; `route_created` and `route_released` have one on their timestamp and `seq`; `decisions` has one on
`submitted_at` and `decision_id`. The grouped reads of `lease_facts`, `epoch_owners`, `usage_facts`, and `chunk_bounces`
use their existing `(tenant_id, chunk_id, …)` indexes. The migration adds these and drops none:

```sql
CREATE INDEX ix_escalations_tenant_chunk_recorded_id    ON escalations        (tenant_id, chunk_id, recorded_at, id);
CREATE INDEX ix_requeues_tenant_chunk_requeued          ON requeues           (tenant_id, chunk_id, requeued_at);
CREATE INDEX ix_chunk_pause_facts_tenant_chunk_id_id    ON chunk_pause_facts  (tenant_id, chunk_id, id);
CREATE INDEX ix_route_token_minted_tenant_chunk_minted  ON route_token_minted (tenant_id, chunk_id, minted_at, seq);
```

It runs on both dialects. `mixed_fleet`, the probe's fixture
([probe](../research/current-model/probe/test_reconstitution_probe.py)) moved into `tests/support/` and extended with
migrations, bounces, hub-node polls, PR markers, a gate node, and a dependency edge, is the fixture every budget is
measured on.
