# Routes and wire shapes

The header and per-concept routes that replace reading the whole `ChunkDetail`, and the change frame that names the
concepts an event touched. Paths are under `blizzard/src/blizzard/`, read on `master` at `15d04ff1e`.

## System

| Module                      | Holds                                                                                        |
| --------------------------- | -------------------------------------------------------------------------------------------- |
| `wire/chunk.py`             | `ChunkHeader`, the concept views, `ChunkConcept`; `ChunkSummary` and `ChunkDetail` unchanged |
| `wire/sse.py`               | `ChunkChangedPayload.concepts`                                                               |
| `hub/api/chunk_concepts.py` | The concept routes, mounted on both planes                                                   |
| `hub/api/chunk_views.py`    | `ChunkSummary` rendered from `ChunkCard`                                                     |
| `hub/api/chunk_detail.py`   | `ChunkDetail` composed from the header and every concept view                                |
| `hub/cli/chunk.py`          | `chunk get` reads the header and the concept routes its lines print                          |

## Interfaces

### Endpoints

Each route is served on the operator plane under `/api` (`FLEET_VIEW`) and on the runner plane under `/api/fleet`
(runner principal), with the same handler, as `GET /chunks/{id}` is today. `404` with
`urn:blizzard:problem:chunk-not-found` for an unknown, grouped, or deleted chunk on every route.

| Method and path                     | Response                   | Loads                                                                                                                                     | Read by                                                                                                     |
| ----------------------------------- | -------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| `GET /chunks`                       | `ChunksPageView`           | page records, `cards_for`                                                                                                                 | board, runners and delivery pages, CLI list                                                                 |
| `GET /chunk-counts`                 | `ChunkCountsView`          | `status_counts`                                                                                                                           | board lane heads                                                                                            |
| `GET /chunks/{id}/header`           | `ChunkHeader`              | record, holder candidates, dependents, `states_by_id` of the chunk, its holder candidates and prerequisites, delivery and spend summaries | page and dock header, actions menu, facts panel, CLI `chunk get`, runner-web                                |
| `GET /chunks/{id}/movement`         | `ChunkMovementView`        | `state_of`, `MovementHistory`                                                                                                             | timeline, node history, transcripts context, delivery drawer, worker `history` and `asks`, CLI `chunk get`  |
| `GET /chunks/{id}/asks`             | `ChunkAsksView`            | `state_of`, `AsksHistory`                                                                                                                 | asks and escalation panels, worker `asks` and `notes`, CLI `chunk get`                                      |
| `GET /chunks/{id}/delivery`         | `ChunkDeliveryView`        | `state_of`, `DeliveryHistory`, flow record, targets                                                                                       | delivery panel and drawer, CLI `chunk get`                                                                  |
| `GET /chunks/{id}/bounces`          | `ChunkBouncesView`         | `state_of`, `BouncesHistory`                                                                                                              | timeline, delivery drawer, worker `history`, CLI `chunk get --json`                                         |
| `GET /chunks/{id}/spend`            | `ChunkSpendView`           | `state_of`, `SpendHistory`                                                                                                                | timeline per-step cost, CLI `chunk get --json`                                                              |
| `GET /chunks/{id}/artifact-history` | `ChunkArtifactHistoryView` | record, every epoch's artifacts                                                                                                           | artifacts tab and page, step drawer, timeline join, worker `artifacts --all-epochs`, CLI `chunk get --json` |
| `GET /chunks/{id}/dependencies`     | `ChunkDependenciesView`    | `state_of`, dependency edges, `states_by_id` of neighbours                                                                                | facts panel, actions menu, CLI `chunk get`                                                                  |
| `GET /chunks/{id}`                  | `ChunkDetail`              | all of the above, each once, on one read unit                                                                                             | external callers until retired (`decision:chunk-domain-split/chunk-detail-retirement`)                      |

A concept route other than artifact history loads the chunk's state as well as its history, because a view's
current-node, pending, and open fields are read off the state.

`blizzard hub chunk get` prints what it prints today: the header's lines, `history` from the Movement view, `escalation`
from the Asks view, `flow_places` and `repository_targets` from the Delivery view, and `blocked` and `neighborhood` from
the Dependencies view. `chunk get --json` also fetches the Bounces, Spend, and artifact-history routes and prints the
header and all eight views merged, in `ChunkDetail`'s field order.

`ChunkSummary` keeps every field. `ChunkView.summary()` renders it from a `ChunkCard` and the page's batched record
reads; nothing about the list's request or response changes.

### Wire shapes

Every concept view uses the field names and types `ChunkDetail` uses for the same data, so a decoder written for
`ChunkDetail`, such as the worker's `ChunkAsksSource`, decodes the union of the views it needs unchanged.

```python
# wire/chunk.py
class ChunkConcept(StrEnum):
    LIFECYCLE = "lifecycle"; MOVEMENT = "movement"; CLAIM = "claim"; ASKS = "asks"
    DELIVERY = "delivery"; BOUNCES = "bounces"; SPEND = "spend"

class ChunkHeader(WireModel):
    """What a chunk's page shows before any panel opens."""
    chunk_id: str
    graph_id: str
    graph_name: str | None = None
    graph_created_at: str | None = None
    project_id: str | None = None
    project_slug: str | None = None
    project_name: str | None = None
    urgency: UrgencyRef | None = None
    work_refs: list[WorkRefView] = []
    environments_wanted: int
    default_model: list[str] = []
    default_effort: str | None = None
    default_harnesses: list[str] = []
    intended_migration: IntendedMigrationView | None = None
    status: Annotated[ChunkStatus | Unrecognized, OPEN]
    status_if_paused: Annotated[ChunkStatus | Unrecognized, OPEN] | None = None
    terminal: bool = False
    pause: PauseView | None = None
    pausable: bool = False
    completable: bool = False
    deletable: bool = False
    delete_refusal: Annotated[ChunkDeleteRefusal | Unrecognized, OPEN] | None = None
    promotable: bool = False
    graph_editable: bool = False
    current_node_id: str | None
    current_node_name: str | None = None
    current_node_terminal: bool = False
    latest_epoch: int | None
    route: RouteView | None = None
    blocked: BlockedView | None = None
    cost: ChunkUsageTotalView                     # SpendSummary
    landed: bool = False                          # DeliverySummary
    awaiting_external_merge: bool = False         # DeliverySummary

class ChunkMovementView(WireModel):
    chunk_id: str
    current_node_id: str | None
    current_node_name: str | None = None
    current_node_terminal: bool = False
    latest_epoch: int | None
    history: list[TransitionView] = []
    migrations: list[MigrationView] = []
    restarts: list[RestartView] = []
    requeues: list[RequeueView] = []

class ChunkAsksView(WireModel):
    chunk_id: str
    questions: list[QuestionView] = []
    decision: DecisionView | None = None
    resolutions: list[ResolutionView] = []
    escalation: ChunkEscalationView | None = None

class ChunkDeliveryView(WireModel):
    chunk_id: str
    open_prs: list[PrView] = []
    closed_prs: list[PrView] = []
    landed_repos: list[LandedRepoView] = []
    landed: bool = False
    awaiting_external_merge: bool = False
    pending: PendingView | None = None
    flow_places: list[ChunkFlowPlaceView] = []
    flow_record: list[FlowFactView] = []
    repository_targets: list[ChunkRepositoryTargetView] = []

class ChunkBouncesView(WireModel):
    chunk_id: str
    bounces: list[BounceView] = []

class ChunkSpendView(WireModel):
    chunk_id: str
    cost: ChunkUsageTotalView
    usage: list[ChunkUsageView] = []

class ChunkArtifactHistoryView(WireModel):
    chunk_id: str
    artifacts: list[ArtifactView] = []

class ChunkDependenciesView(WireModel):
    chunk_id: str
    blocked: BlockedView | None = None
    neighborhood: ChunkNeighborhoodView           # today's type, unchanged
```

`ChunkDetail` is the field-for-field union of `ChunkHeader` and every concept view, rendered by the same helpers
(`engineering:per-concept-reads`). A test asserts the union of their field names equals `ChunkDetail`'s. Where two carry
the same field, they are rendered from the same load in a composed detail; across separate requests the header's `cost`,
a SQL sum, wins over the Spend view's, which equals it within float summation, so a `cost` compared across the split is
compared at the CLI's rendered precision.

### Change frames

```python
# wire/sse.py                                                     engineering:per-concept-invalidation
class ChunkChangedPayload(WireModel):
    ...                                   # every field it has today
    concepts: list[ChunkConcept] | None = None
    # The concepts whose facts the write recorded. None from a hub that predates this field: the client refetches
    # every concept. An empty list means only the record changed (urgency, defaults, graph pin).
```

Each write path sets `concepts` to the concept of every fact table its unit wrote, by the registry: each write port's
result carries its concept, the unit collects them as it commits, and `ChunkFrameLoader.publish` takes them as
`concepts=`. A resolving transition names Movement only; the web refreshes the Asks panel for it because the Asks view
reads Movement ([web.md](./web.md#live-invalidation)). The hub's other chunk events name their concept by type:

| Event                                  | Concepts it implies |
| -------------------------------------- | ------------------- |
| `question-asked`, `question-answered`  | Asks                |
| `decision-opened`, `decision-resolved` | Asks                |
| `flow-changed`                         | Delivery            |
| `event-logged` with a `chunk_id`       | none                |

Every frame naming a chunk also refetches its header and its dependencies, since status may follow from any concept and
a dependency's blocked state follows from status.

## Flows

```mermaid
sequenceDiagram
  participant Web as Chunk page
  participant Hub
  Web->>Hub: GET /api/chunks/{id}/header
  par panels open on the General tab
    Web->>Hub: GET /api/chunks/{id}/asks
    Web->>Hub: GET /api/chunks/{id}/delivery
    Web->>Hub: GET /api/chunks/{id}/dependencies
  end
  Note over Web: Node history tab opened
  par
    Web->>Hub: GET /api/chunks/{id}/movement
    Web->>Hub: GET /api/chunks/{id}/bounces
    Web->>Hub: GET /api/chunks/{id}/spend
    Web->>Hub: GET /api/chunks/{id}/artifact-history
  end
  Hub-->>Web: SSE chunk-changed {chunk_id, concepts: ["asks"]}
  Web->>Hub: GET /api/chunks/{id}/header
  Web->>Hub: GET /api/chunks/{id}/asks
```

The concept requests carry only the chunk id, so the page sends them alongside the header request, never after it.
