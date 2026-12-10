# The chunk's concepts

The types that replace `ChunkFacts`: one summary and one full form per concept, the composites built from them, and the
status derivation. Source paths are under `blizzard/src/blizzard/` and test paths under `blizzard/tests/`, read on
`master` at `15d04ff1e`. Signatures are illustrative: they fix the contract, not the code.

## System

| Module                              | Holds                                                                                                |
| ----------------------------------- | ---------------------------------------------------------------------------------------------------- |
| `hub/domain/chunk/model.py`         | `Chunk`, unchanged; the fact row types (`TransitionFact`, …), unchanged                              |
| `hub/domain/chunk/lifecycle.py`     | `LifecycleSummary`, `LifecycleHistory`                                                               |
| `hub/domain/chunk/movement.py`      | `MovementSummary`, `LatestMovement`, `TransitionMark`, `VisitMark`, `RestartMark`, `MovementHistory` |
| `hub/domain/chunk/claim.py`         | `ClaimSummary`, `RouteMark`, `ClaimHistory`                                                          |
| `hub/domain/chunk/asks.py`          | `AsksSummary`, `AsksHistory`                                                                         |
| `hub/domain/chunk/delivery_read.py` | `DeliverySummary`, `DeliveryHistory` (today's `DeliveryRead` splits into them)                       |
| `hub/domain/chunk/bounces.py`       | `BouncesSummary`, `BouncesHistory`                                                                   |
| `hub/domain/chunk/spend.py`         | `SpendSummary`, `SpendHistory`; `UsageTotal` moves here unchanged                                    |
| `hub/domain/chunk/state.py`         | `ChunkState`, `ChunkCard`, `VisitFacts`, `derive_status`, the shape protocols                        |
| `support/chunk_state.py` (tests)    | `reference_fold` and `reference_status`, the oracle `ChunkState` is tested against                   |

A concept module imports no other concept module. Every derivation that reads two concepts lives in `state.py`, on the
composite that holds both. `ChunkFacts`, `RouteHistory`, and `MOVEMENT_FAMILIES` / `TICK_STATUS_FAMILIES` are deleted
once their last caller moves.

The summary types are new; they are not fact row types. A summary's mark types (`TransitionMark`, `RouteMark`, …) carry
the columns their readers need, which a fact row type may not.

## Domain

### Summaries

Each summary holds only newest facts, counts, totals, per-node values, operator actions, delivery attempts,
repositories, flows, and facts still open. None holds a fact list that grows with the work done on the chunk
(`engineering:summary-and-full`). A summary holds raw values of its own concept; it never holds a value that needs
another concept to decide.

Where a newest row is chosen, the summary query orders by the key the domain orders by today. Escalations, decisions,
and bounces load unordered today, so a tie on their instant has no defined winner; the summary breaks it by row id
descending, and the reference fold uses the same key.

```python
# hub/domain/chunk/lifecycle.py
@domain_model
@dataclass(frozen=True)
class LifecycleSummary:
    newest_promoted_at: datetime | None
    newest_demoted_at: datetime | None
    newest_pause: PauseFact | None       # newest pause or resume fact, by its row id as today
    stopped_at: datetime | None
    stopped_by: str | None
    completed_at: datetime | None        # operator completion only; the terminal transition is Movement's
    completed_by: str | None

    def promoted(self) -> bool: ...                  # newest promotion strictly later than newest demotion
    def open_pause(self) -> PauseFact | None: ...    # newest_pause, when it reads paused
    def completion_outranks_stop(self) -> bool: ...

# hub/domain/chunk/movement.py
@domain_model
@dataclass(frozen=True)
class LatestMovement:
    """The newest transition, migration, or restart by MovementKind.order_key."""
    kind: MovementKind
    node_id: str | None
    executor: Executor
    graph_id: str | None
    epoch: int
    recorded_at: datetime

@domain_model
@dataclass(frozen=True)
class TransitionMark:
    """The newest transition, which a later migration or restart does not replace for its readers."""
    transition_id: str
    from_node_id: str | None
    to_node_id: str
    choice_name: str | None
    executor: Executor
    graph_id: str | None
    epoch: int
    recorded_at: datetime

@domain_model
@dataclass(frozen=True)
class VisitMark:
    """The newest exit from one node, by a transition or a migration; graph progress resolves its names."""
    epoch: int
    from_graph_id: str | None
    from_node_id: str
    to_graph_id: str | None
    to_node_id: str

@domain_model
@dataclass(frozen=True)
class RestartMark:
    """One operator restart. Restarts are operator actions, so the tuple stays small."""
    epoch: int
    to_node_id: str
    recorded_at: datetime
    decision_id: str | None              # the gate decision the restart resolved, if any

@domain_model
@dataclass(frozen=True)
class MovementSummary:
    latest: LatestMovement | None
    newest_transition: TransitionMark | None
    newest_requeue_at: datetime | None   # supersedes an escalation
    restarts: tuple[RestartMark, ...]    # oldest first by (recorded_at, epoch), as the tick's restart_epochs is
    last_visits: tuple[VisitMark, ...]   # one per node left, across graph versions

    def current_node_id(self) -> str | None: ...
    def arrival_epoch(self) -> int | None: ...       # latest.epoch: the newest movement is the current visit's arrival
    def is_terminal(self) -> bool: ...               # latest is the newest transition, to the reserved terminal node
    def terminal_at(self) -> datetime | None: ...
    def enters_hub_node(self) -> bool: ...
    def entered_by_restart(self) -> bool: ...
    def newest_restart_at(self) -> datetime | None: ...
    def restarted_past(self, epoch: int) -> bool: ...
    def transition_graph_off_pin(self, pin: str) -> str | None: ...   # over newest_transition

# hub/domain/chunk/claim.py         (decision:chunk-domain-split/claim-concept may fold this into Movement)
@domain_model
@dataclass(frozen=True)
class RouteMark:
    route_id: str
    runner_id: str
    workspace_id: str
    environment_ids: tuple[str, ...]
    created_at: datetime
    seq: int

@domain_model
@dataclass(frozen=True)
class ClaimSummary:
    newest_route: RouteMark | None               # by (created_at, seq), as RouteHistory.newest orders today
    newest_release: RouteReleasedFact | None     # by (released_at, seq)
    newest_token: RouteTokenMintedFact | None    # by (minted_at, seq), among tokens at or after newest_route's seq
    newest_mint_at: datetime | None              # supersedes an escalation
    first_mint_at: datetime | None               # `started_at`
    max_lease_epoch: int | None
    max_owner_epoch: int | None

    def live_route(self) -> RouteMark | None: ...  # newest_route unless newest_release's key is later
    def live_token(self) -> RouteTokenMintedFact | None: ...  # newest_token while live_route() stands

# hub/domain/chunk/asks.py
@domain_model
@dataclass(frozen=True)
class AsksSummary:
    newest_escalation: EscalationFact | None
    open_questions: tuple[QuestionFact, ...]       # unanswered, oldest first by (asked_at, question_id)
    newest_unresolved: DecisionFact | None         # newest decision with no resolution row and no restart resolving it
    unconsumed: tuple[DecisionFact, ...]           # decisions no closure table carries, with `resolved` and `escalated`

    def waiting_on_human(self) -> bool: ...        # an open question or newest_unresolved, today's rule
    def open_questions_at(self, epoch: int) -> tuple[QuestionFact, ...]: ...

# hub/domain/chunk/delivery_read.py
@domain_model
@dataclass(frozen=True)
class DeliverySummary:
    landed: bool
    landed_repos: tuple[LandedRepo, ...]
    open_prs: tuple[PrRef, ...]
    closed_prs: tuple[PrRef, ...]        # one per pull request opened: a delivery attempt, not a loop
    awaiting_external_merge: bool
    flow_places: tuple[FlowPlace, ...]

# hub/domain/chunk/bounces.py
@domain_model
@dataclass(frozen=True)
class BouncesSummary:
    count: int
    latest: BounceFact | None            # by recorded_at as today, then id; with its withdrawn and rework submissions

    def over_cap(self, cap: int) -> bool: ...

# hub/domain/chunk/spend.py
@domain_model
@dataclass(frozen=True)
class SpendSummary:
    total: UsageTotal                    # built by UsageTotal.of_grouped_sums from a grouped query
```

The Delivery summary is built as today's `DeliveryRead` is, through `delivery_declarations_for` with captured targets,
because a `no-code/` marker beside commits decides whether a pull request reads open or closed. It reads only the commit
rows `GitCommits.of` keeps, each repo's newest epoch, and only for a chunk with a `no-code/` marker, so it stays
bounded. The delivery reconcile path, which reads every commit, takes `DeliveryHistory`. Whether a hub node's poll is
pending is the Delivery view's, from `DeliveryHistory` and the state, as `hub_node_pending` is today; no summary holds
it.

### Full forms

A full form holds the concept's rows, or the store's richer read of them where a view renders more than a fact row
carries. It carries every query that needs history, and it does not repeat the summary's methods: code that needs both
holds both.

```python
@domain_model
@dataclass(frozen=True)
class MovementHistory:
    transitions: tuple[TransitionFact, ...]
    migrations: tuple[MigrationFact, ...]
    restarts: tuple[RestartFact, ...]
    requeues: tuple[RequeueFact, ...]

    def arrival_epoch_at(self, node_id: str) -> int | None: ...

@domain_model
@dataclass(frozen=True)
class AsksHistory:
    """Today's question and decision store reads, which carry the text, options, choices, and checks the view shows."""
    questions: tuple[NodeQuestion, ...]
    decision: GateDecision | None
    resolutions: tuple[GateResolution, ...]
    escalations: tuple[EscalationFact, ...]

@domain_model
@dataclass(frozen=True)
class ClaimHistory:
    leases: tuple[LeaseFact, ...]
    epoch_owners: tuple[EpochOwnerFact, ...]
    routes_created: tuple[RouteCreatedFact, ...]
    routes_released: tuple[RouteReleasedFact, ...]
    route_tokens: tuple[RouteTokenMintedFact, ...]

class LifecycleHistory: ...   # every promotion, demotion, pause, stop, and completion fact
class DeliveryHistory: ...    # every landing, landed repo, hub-node poll, PR marker, commit, and the flow record
class BouncesHistory: ...     # every bounce, with the submissions that withdrew or reworked it
class SpendHistory: ...       # every usage row; `total` equals SpendSummary.total within float summation
```

Every method on `ChunkFacts` today moves to the one concept whose facts it reads, or to `ChunkState` or `VisitFacts`
when it reads several. [domain-model.md](../research/current-model/domain-model.md) lists the 53 and what each reads.

### The chunk's state

`ChunkState` is the smallest shape anything that needs a status holds: the record and the four summaries status reads.
It owns every derivation that crosses those four.

```python
# hub/domain/chunk/state.py
@domain_model
@dataclass(frozen=True)
class ChunkState:
    chunk: Chunk
    lifecycle: LifecycleSummary
    movement: MovementSummary
    claim: ClaimSummary
    asks: AsksSummary

    def status(self) -> ChunkStatus:
        return derive_status(self.lifecycle, self.movement, self.claim, self.asks)

    def status_if_paused(self) -> ChunkStatus: ...
    def admits(self, verb: ChunkVerb) -> bool: ...          # CHUNK_VERB_LEGALITY over status(), unchanged
    def current_node(self, graph: Graph) -> Node | None: ... # current node id, else the graph's entry node, as today
    def completed_at(self) -> datetime | None: ...          # the unoutranked stop, else operator completion, else the
                                                            # terminal transition, as today
    def finished_before(self, instant: datetime) -> bool: ...
    def latest_epoch(self) -> int | None: ...               # max of lease, owner, and restart epochs
    def epoch_floor(self) -> int: ...
    def open_escalation(self) -> EscalationFact | None: ...  # open_escalation(lc, mv, cl, asks) below
    def open_escalation_at(self, epoch: int) -> EscalationFact | None: ...
    def visit_decisions(self, node_id: str) -> tuple[DecisionFact, ...]: ...  # unconsumed, at node_id, at or above
                                                                                 # the arrival epoch
    def current_visit_decision(self) -> DecisionFact | None: ...
    def live_gate(self) -> DecisionFact | None: ...
    def requeue_reopens_gate(self, node_id: str) -> bool: ...
    def awaits_exit_from(self, visit: "VisitFacts") -> bool: ...   # no exit in the visit, and no later epoch fenced
    def is_ready_but_for_pause(self) -> bool: ...
    def delivering_at(self, node_id: str, epoch: int) -> bool: ...

    @staticmethod
    def terminal_verdict(state: "ChunkState") -> bool: ...  # what a fenced write is handed

# A board card: the state plus the summaries the card shows. The board, runners, and delivery pages and the CLI list
# use it.
@domain_model
@dataclass(frozen=True)
class ChunkCard:
    state: ChunkState
    delivery: DeliverySummary
    bounces: BouncesSummary
    spend: SpendSummary

    @property
    def chunk(self) -> Chunk: ...                            # each of these three delegates to state
    def status(self) -> ChunkStatus: ...
    def admits(self, verb: ChunkVerb) -> bool: ...
```

`derive_status` is today's ladder, rung for rung, over the four summaries (`engineering:status-from-summaries`). It
takes no record, so `status_counts` and `live_statuses` derive statuses from summaries loaded by id without reading
chunk records. The cross-concept derivations it needs are functions over the summaries in `state.py`, and `ChunkState`'s
methods delegate to them.

```python
def completed_at(lc: LifecycleSummary, mv: MovementSummary) -> datetime | None: ...
def open_escalation(lc, mv, cl, asks) -> EscalationFact | None:
    """open_escalation_of over the newest escalation and the newest mint, requeue, restart, and completed_at()."""

def derive_status(lc: LifecycleSummary, mv: MovementSummary, cl: ClaimSummary, asks: AsksSummary,
                  *, paused: bool | None = None) -> ChunkStatus:    # status_if_paused passes paused=True
    paused = lc.open_pause() is not None if paused is None else paused
    if lc.stopped_at is not None and not lc.completion_outranks_stop():      return ChunkStatus.STOPPED
    if lc.completed_at is not None or mv.is_terminal():                      return ChunkStatus.DONE
    if open_escalation(lc, mv, cl, asks) is not None:                        return ChunkStatus.NEEDS_HUMAN
    if asks.waiting_on_human():                                              return ChunkStatus.WAITING_ON_HUMAN
    if paused:                                                               return ChunkStatus.PAUSED
    if not lc.promoted() and cl.live_route() is None:                        return ChunkStatus.NOT_READY
    if mv.enters_hub_node():                                                 return ChunkStatus.DELIVERING
    if cl.live_route() is not None:                                          return ChunkStatus.RUNNING
    return ChunkStatus.READY
```

### The visit at a node

A write or pass that decides on one node-step reads that step's rows as well as the state. `VisitFacts` is every row
keyed to one `(node_id, epoch)`, complete for that key, so it never answers for a key it was not loaded for.

```python
# hub/domain/chunk/state.py
@domain_model
@dataclass(frozen=True)
class VisitFacts:
    node_id: str
    epoch: int
    transitions_out: tuple[TransitionFact, ...]     # from node_id at epoch: the replay check's accepted target
    migrations_out: tuple[MigrationFact, ...]       # from node_id at epoch, with the landed node's executor
    decisions: tuple[DecisionFact, ...]             # at (node_id, epoch), with `escalated` set
    polls: tuple[HubNodePollFact, ...]              # at (node_id, epoch), oldest first: the hub-node pass

    def accepted_transition_target(self) -> str | None: ...
    def replayed_migration(self) -> MigrationFact | None: ...
    def left(self) -> bool: ...
    def vacated_decision_ids(self) -> frozenset[str]: ...   # what record_decision consults for this key
    def pending_since(self) -> datetime | None: ...         # today's hub_node_pending_since at this key
```

### Shapes a service accepts

A service names the smallest shape it reads as a protocol (`engineering:smallest-shape`). `ChunkState` and `ChunkCard`
satisfy `HasStatus`; a service that also reads a concept's history or a visit takes it as its own argument.

```python
class HasStatus(Protocol):
    @property
    def chunk(self) -> Chunk: ...
    def status(self) -> ChunkStatus: ...
    def admits(self, verb: ChunkVerb) -> bool: ...

class HasMovement(Protocol):
    @property
    def movement(self) -> MovementSummary: ...

# Examples of signatures after the split.
def require_pausable(chunk_id: str, state: HasStatus) -> None: ...
def is_promotable(state: ChunkState) -> bool: ...                   # reads lifecycle.promoted() as well as status
def refuse_incoherent_attempt(state: ChunkState, graph: Graph, from_node: Node, *, epoch: int, ...) -> None: ...
def visit_gate(state: ChunkState, node: Node) -> DecisionFact | None: ...   # AmbiguousGateDecision on two or more
def derive_blocked_prerequisites(edges, statuses: Mapping[str, ChunkStatus]) -> ...  # unchanged: takes statuses
```

### Every other reader

About forty modules read `ChunkFacts` today: the hub-node and flow passes, delivery reconcile, operations, analytics,
tracing, the garden and cadence passes, and the queue, runners, events, and flow-place routes.
[consumers.md](../research/current-model/consumers.md) lists them. Each takes the smallest of these shapes that holds
what it reads, chosen in the slice that moves it:

| What the reader reads                                     | Shape                                    |
| --------------------------------------------------------- | ---------------------------------------- |
| status, verb legality, epochs, current node, open asks    | `ChunkState`, or `states_for` over a set |
| what a board card shows                                   | `ChunkCard`                              |
| one node-step's rows: exits, decisions, polls             | `VisitFacts`, beside the state           |
| a concept's history: every transition, usage row, or poll | that concept's history, beside the state |

### Test support

`reference_fold(rows) -> ChunkState` builds a state from full rows in Python; it is the one place a summary is built
that way. `reference_status(rows)` is today's `ChunkFacts.status()`, `admits`, and terminal verdict, moved into test
support unchanged when `ChunkFacts` is deleted, so `engineering:status-from-summaries` keeps an oracle.
