# Chunk domain split engineering

Engineering requirements for `epic:chunk-domain-split`.

## What already holds

Measured on `master` at `15d04ff1e`; [findings.md](./research/current-model/findings.md) holds the detail.

- **A chunk is one record and one facts object.** `Chunk` holds the stored record; `ChunkFacts` holds all 21 fact
  families and every derivation over them, 53 public methods in all. The split replaces `ChunkFacts`; `Chunk` keeps its
  shape. (`hub/domain/chunk/model.py`)
- **Every load reads every row of every family it names.** One statement per family per 500 chunk ids, no recency
  filter, folded in Python. Statement counts are flat in fleet size; rows read grow with fleet size times history.
  ([reconstitution.md](./research/current-model/reconstitution.md))
- **A narrowed load returns the same type as a full one.** Families not loaded are left empty, and a method that reads
  one answers wrong without error. Only a test that seven families don't move `status()` guards the narrowing.
  (`hub/store/internal/chunk_fact_loading.py`)
- **Status reads four concepts and only their newest facts.** Lifecycle, Movement, Claim, and Asks: 14 families. Each
  rung needs a family's newest fact or whether an open fact is still open. Escalation closure needs only the newest
  escalation and the newest lease mint, requeue, restart, and ending instants. (`ChunkFacts.status`,
  `open_escalation_of`)
- **Graph progress needs one visit per node.** `node_progress` counts only a node's last visit, so its input is bounded
  by graph size, not history. (`hub/domain/graph/progress.py`)
- **The cost contract already accepts SQL-grouped sums.** `UsageTotal.of_grouped_sums` applies the same lower-bound and
  partial rules as `UsageTotal.of` to sums and null counts a query grouped. (`hub/domain/chunk/model.py`)
- **Each concept already writes through its own port.** Lifecycle, movement, questions, decisions, escalations,
  delivery, usage, route, and hub-exec ports exist, and only the read side is one model. (`hub/domain/chunk/ports/`)
- **Each chunk route issues a fixed number of statements, and several read the same facts twice.** Board list 87, lane
  counts 26 (51 with `done_since`), chunk detail 57 to 62, worker detail 64, envelope 45, runner tick 41,
  completion 121. The completion loads the same chunk's full facts three times; the board list loads its page's status
  facts twice. ([reconstitution.md](./research/current-model/reconstitution.md))
- **Two consumers already have shapes of their own.** The runner tick reads `ChunkStatusView`; a worker step reads
  `NodeEnvelope`. The worker's `history`, `asks`, `notes`, and `artifacts --all-epochs` verbs decode slices of the whole
  `ChunkDetail` by field name, so a renamed field breaks them. (`wire/chunk_asks.py`, `wire/history.py`)
- **Live updates invalidate whole objects.** A `chunk-changed` frame stales the chunk's whole detail, its work items and
  transcripts, and the whole board list. (`web/projects/hub/src/app/core/live/hub-live-updates.ts`)
- **The harness already rules how chunk reads are built.** `bzh:facts-not-status`, `bzh:fact-families-declared`,
  `bzh:write-reestablishes-read`, `bzh:bulk-reconstitution`, and `bzh:domain-takes-objects` hold, and this work keeps
  them. (`blizzard-context:/architecture/read-cost.md`, `blizzard-context:/architecture/crash-correctness.md`)

## Brief requirements

- engineering:status-unchanged — For the same facts, the hub derives the same status, verb legality, and terminal
  verdict after the split as before it.
- engineering:no-fact-schema-change — No fact table gains, loses, or changes a column; the split adds only indexes.
- engineering:one-registry — Each concept's tables are named once, in the fact-family registry, and every concept loader
  narrows that registry.

## A chunk is a record and concepts (engineering:concepts)

The hub models a chunk as its stored record plus seven concepts, each owning its fact families and the derivations over
them: Lifecycle (promotion, pause, stop, operator completion), Movement (transitions, migrations, restarts, requeues),
Claim (leases, epoch owners, routes, route tokens), Asks (questions, gate decisions, escalations), Delivery (landing,
landed repos, hub-node polls, PR markers), Bounces, and Spend (usage). Whether Claim stands alone or folds into Movement
is `decision:chunk-domain-split/claim-concept`. No type holds every concept. A derivation that reads two concepts, such
as escalation closure reading Claim and Movement instants, belongs to the composite that holds both. Concepts were
chosen over layers (`decision:chunk-domain-split/concepts-over-layers`). Serves `epic:chunk-domain-split`.

Acceptance:

- `ChunkFacts` no longer exists.
- Every fact family in the registry belongs to exactly one concept, checked by a unit test over the registry.

## Summary and full shapes (engineering:summary-and-full)

Each concept has two distinct types: a summary holding only what status, the board, and the runner tick read, and a full
form holding the concept's whole history. A summary never carries a field or method that needs the full history, so code
holding a summary cannot reach history by mistake (`decision:chunk-domain-split/distinct-shapes`). A summary's size per
chunk is bounded by a constant, by the chunk's graph size, by the operator actions taken on it, by its repositories and
flows, by the pull requests opened for it, or by the facts still open on it (unanswered questions, unconsumed gate
decisions), never by the work done on it: its loops, leases, commits, usage, or polls. Size here is rows returned to the
hub; a grouped sum or newest-row query still scans one chunk's rows through its index. Serves `epic:chunk-domain-split`.

Acceptance:

- A type check fails when a summary is passed where the full form is required.
- For every concept, the rows the hub receives to load a summary of one chunk are the same with 1 epoch of history as
  with 50.

## Status derives from summaries (engineering:status-from-summaries)

A chunk's status, verb legality, and terminal verdict derive from the Lifecycle, Movement, Claim, and Asks summaries
alone, in one function that keeps today's nine-rung ladder, so the result stays what `engineering:status-unchanged`
promises.

Acceptance:

- A property test over generated fact histories gives the same status, `admits` for every verb, and terminal verdict
  from the summaries as a reference fold over the full rows. The reference fold is today's ladder, kept as test support
  when `ChunkFacts` is deleted, so the test outlives it.
- A second property test gives the same summaries loaded from the database as folded in Python from the same facts' full
  rows.

## Typed loads (engineering:typed-loads)

Every chunk read returns the type of what it loaded. A loader asked for summaries returns summary types; a loader asked
for one concept's history returns that concept's full type. No load returns an object with parts left empty. Each plural
loader keeps the `bzh:bulk-reconstitution` contract: one call per id set, a bounded number of statements per id batch,
and unknown ids dropped. Serves `epic:chunk-domain-split`.

## Services take the smallest shape (engineering:smallest-shape)

A domain service or rule declares the smallest shape it reads, as a protocol it accepts, and any larger shape that
satisfies the protocol can be passed. A write that decides on status re-reads, under the chunk lock, the summaries its
decision read, not the full history (`bzh:write-reestablishes-read`). Serves `epic:chunk-domain-split`.

## Summaries counted by the database (engineering:counted-not-concluded)

A summary loader may have the database select newest rows, ordered by a key the domain names, such as
`MovementKind.order_key`, count, sum, or take a maximum, and may compare the chunk's route write counter. It may filter
on whether a row referencing a fact by its key exists, such as an answer to a question or a movement that consumed a
decision, because that relation is recorded by the schema, as today's `not_closed_clause` reads it. It never puts a
domain rule in SQL: supersession by time, precedence, and cost partiality are decided by the domain over the values the
query returned, as `UsageTotal.of_grouped_sums` does today (`decision:chunk-domain-split/counted-not-concluded`).

Acceptance:

- No summary query's `WHERE` or `CASE` compares instants across two fact tables.

## Read once, chosen up front (engineering:read-once)

Each request names the shapes it loads, chooses them before it renders, and runs each loader at most once per read unit.
The one exception is a decision that reads, in the same unit, what that unit just wrote: it loads once more after the
write. A view renders from loaded values and holds no repository. Serves `epic:chunk-domain-split`.

Acceptance:

- A component test per route fails when a loader in the route's read-unit table runs twice in one read unit, other than
  once after a write in the same unit.

## Per-concept reads (engineering:per-concept-reads)

The chunk page, the board dock, the delivery drawer, the CLI, and the worker read a chunk as a header plus the full
concepts they show, each from its own route, instead of the whole `ChunkDetail`. A per-concept route returns the same
field names `ChunkDetail` uses today, so the worker's slice models decode it unchanged. `ChunkDetail` stays served,
composed from the concept loaders, until no first-party consumer reads it
(`decision:chunk-domain-split/chunk-detail-retirement`). Serves `epic:chunk-domain-split`.

Acceptance:

- No web, CLI, or worker code outside compatibility tests calls `GET /api/chunks/{id}` or `GET /api/fleet/chunks/{id}`;
  the runner's relay of the detail route goes once runner-web reads the header and concept routes.
- `blizzard hub chunk get` prints the same lines for the same chunk before and after, and `chunk get --json` emits the
  same object.
- The compatibility checker reports no break for any existing wire field.

## Per-concept invalidation (engineering:per-concept-invalidation)

A chunk event names the concepts whose facts it changed. The web refetches a chunk's header, its dependencies, and every
panel whose view reads a named concept, and every frame naming the chunk also refetches its work items, its transcripts,
and its open transcript segment, as the shared key prefix does today. An event without the field refetches all of them,
so an older hub's events still work; an event naming no concept refetches only the header, dependencies, work items, and
transcripts. No panel refreshes later than it does today. Serves `epic:chunk-domain-split`.

Acceptance:

- A question answered on a chunk refetches its header and its Asks panel, and not its Movement, Bounces, or Spend
  panels.
- A requeue, lease, restart, or completion refetches the Asks and Delivery panels, whose views read the escalation.

## Query budgets (engineering:query-budgets)

**Proposed.** Each route below is pinned by a component test to at most this many statements, and the rows it returns to
the hub per chunk to a bound independent of the work done on the chunk, on the fixture in
[the probe](./research/current-model/probe/test_reconstitution_probe.py) extended with every fact family. The row bound
is the larger gain: today a board page returns every lease, transition, and usage row of every chunk on it to the hub.
[loading.md](./spec/loading.md#statements-per-route) derives each budget. Serves `epic:chunk-domain-split`.

| Route                                                 | Today                   | Budget |
| ----------------------------------------------------- | ----------------------- | ------ |
| `GET /api/chunks` (board list page)                   | 87                      | 58     |
| `GET /api/chunk-counts`, with or without `done_since` | 26 or 51                | 26     |
| `GET /api/chunks/{id}/header`                         | 57 to 62 (detail route) | 54     |
| `GET /api/fleet/chunks/{id}/envelope`                 | 45                      | 41     |
| `GET /api/fleet/chunk-statuses`                       | 41                      | 37     |
| `POST /api/fleet/chunks/{id}/completions`             | 121                     | 107    |
| The same completion, arriving at a gate node          | 148, derived            | 132    |

Acceptance:

- Each budget is a `count_queries` assertion in the route's component test.
- Rows returned to the hub by the board list, lane counts, header, envelope, and runner tick are the same with 3 fail
  loops per chunk as with 30.
