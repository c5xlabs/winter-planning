# The runner and the fleet worker

What the runner tick, the worker's step envelope, a completion and the other locked writes, and the worker's chunk verbs
read after the split. Paths are under `blizzard/src/blizzard/`, read on `master` at `15d04ff1e`.

## System

| Module                                                                                     | Change                                                                                                                  |
| ------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------- |
| `hub/api/chunk_statuses.py`                                                                | `ChunkStatusView` rendered from `ChunkState` and `SpendSummary`                                                         |
| `hub/domain/execution/envelope.py`                                                         | `Envelope.current` takes `ChunkState`; `Arrival.of_movement` reads `LatestMovement`                                     |
| `hub/domain/execution/apply.py`, `completion.py`, `gate_arrival.py`                        | Decide on `ChunkState` plus `VisitFacts` at the submitted `(node, epoch)`                                               |
| `hub/domain/execution/claim.py`, `release.py`, `detach.py`, `decisions.py`, `questions.py` | Each locked `load_facts` becomes `state_of`, or `states_for` for a set, plus `visit_at` where it reads one visit's rows |
| `hub/api/fleet.py`                                                                         | `submit_completion` reads the state once before the apply                                                               |
| `hub/api/chunk_frames.py`                                                                  | The post-write frame reads the state, not full facts                                                                    |
| `runner/api/history.py`, `chunk_asks.py`, `chunk_notes.py`, `artifacts.py`                 | The worker verbs fetch concept routes through `HubProxies` and merge the bodies before decoding                         |
| `runner/api/chunk_detail.py`                                                               | Runner-web's proxy relays the header and concept routes; its relay of the detail route goes once runner-web reads them  |
| `runner/hub/internal/http_hub.py`                                                          | `chunk_definitively_missing` reads the header's status code                                                             |

`ChunkStatusView`, `NodeEnvelope`, `ApplyResponse`, and every worker slice model keep their fields. The runner sees no
wire change.

## Interfaces

### The runner tick

```python
# hub/api/chunk_statuses.py
def chunk_statuses(ids: Sequence[str], ...) -> list[ChunkStatusView]:
    records = records_port.get_many(ids)
    states = states_port.states_for(list(records.values()))          # four summaries, no history
    spend = states_port.spend_for(list(records.values()))             # one grouped SUM statement
    return [status_view(states[i], spend[i], choices) for i in ids if i in states]   # request order, as today
```

| `ChunkStatusView` field      | Source after the split                                                                            |
| ---------------------------- | ------------------------------------------------------------------------------------------------- |
| `status`, `pause`            | `ChunkState.status()`, `LifecycleSummary.open_pause()`                                            |
| `latest_epoch`               | `ChunkState.latest_epoch()`                                                                       |
| `restart_epochs`             | the epochs of `MovementSummary.restarts`                                                          |
| `cost`                       | `SpendSummary.total`; today every usage row is summed in Python                                   |
| `decision`                   | `ChunkState.current_visit_decision()` and resolved choices                                        |
| route and environment fields | `ClaimSummary.live_route()`, a `RouteMark` with the route id, runner, workspace, and environments |

### The step envelope

```python
# hub/domain/execution/envelope.py
@classmethod
def current(cls, chunk: Chunk, graph: Graph, state: ChunkState, artifacts: list[StoredArtifact], *,
            label: WorkRefLabel | None = None) -> "Envelope":
    node = state.current_node(graph) if state.admits(ChunkVerb.READ_ENVELOPE) else None   # else the entry node
    if node is None:
        raise NoCurrentNode(chunk.chunk_id)
    return cls(chunk=chunk, graph=graph, node=node, artifacts=artifacts, epoch=state.epoch_floor(),
               arrival_addendum=Arrival.of_movement(graph, state.movement).addendum,
               entered_by_restart=state.movement.entered_by_restart(), label=label)
```

`Arrival.of_movement` gives the addendum of the arrival edge when the latest movement is a transition, from
`newest_transition`'s `from_node_id` and `choice_name`, and none for a migration or restart, as `Arrival.of_facts` does
today. The route reads the record, then `state_of(record)`, which reuses the record's graph pin. Usage, bounces, polls,
and landing are no longer read.

### The completion write path

Today a completion loads the chunk's full facts three times: 81 of its 121 statements. After the split it loads the
chunk's state three times and the submitted visit's rows once, under the lock.

```python
# hub/api/fleet.py
def submit_completion(chunk_id, submission, ...):
    chunk = records.get(chunk_id)
    before = states.state_of(chunk)                                  # prev_status for the frame; the apply's input
    result = applies.apply(chunk, before, submission, ...)
    after = frames.state_after_write(chunk, result.graphs)           # state_of again, for the chunk-changed frame
    ...

# hub/domain/execution/apply.py
with self._transactions.begin() as unit:
    locked = unit.lock_chunks([chunk.chunk_id])
    state = self._states.state_of(chunk, transaction=locked)         # bzh:write-reestablishes-read
    if state is None:                                                # deleted or grouped since the pre-read
        return ApplyResult.failure(f"unknown chunk {chunk.chunk_id}")
    visit = self._states.visit_at(chunk.chunk_id, node_id=submission.from_node_id, epoch=submission.epoch,
                                  transaction=locked)
    raced = landed_under_lock(visit, submission)                     # replay: accepted target or migration at the key
    ...
    terminal = ChunkState.terminal_verdict(state)                    # handed to the fenced write, as today
```

What the locked checks read, and where it comes from:

| Locked check                              | Reads                                                                        | From                                                    |
| ----------------------------------------- | ---------------------------------------------------------------------------- | ------------------------------------------------------- |
| `landed_under_lock`, `replayed_migration` | accepted transition target and migration at the key                          | `VisitFacts`                                            |
| `refuse_incoherent_attempt`               | epoch floor, current node, open escalation and open questions at the epoch   | `ChunkState`                                            |
| `visit_gate`, `AmbiguousGateDecision`     | every unconsumed decision of the current visit                               | `ChunkState`                                            |
| `re_escalates`                            | open escalation at the epoch                                                 | `ChunkState`                                            |
| `_exit_claimant`                          | a restart at the submitted epoch into the submitted node, and the live route | `MovementSummary.restarts`, `ClaimSummary.live_route()` |
| `open_graph_gate_on_arrival`              | terminal verdict; vacated decisions at the gate's key                        | `ChunkState`, `VisitFacts`                              |

Gate arrival runs after the unit's movement write, in the same unit, so it reads `state_of` and `visit_at` at the gate's
`(node, epoch)` again rather than reusing the state read before the write (`bzh:write-reestablishes-read`).

| Read in one completion         | Today          | After                      |
| ------------------------------ | -------------- | -------------------------- |
| Before the apply               | full facts, 27 | state, 21                  |
| Under the chunk lock           | full facts, 27 | probe 2, state 21, visit 4 |
| After arriving at a gate node  | full facts, 27 | state 21, visit 4          |
| After the write, for the frame | full facts, 27 | state, 21                  |

Each state load reuses the record's graph pin. The frame's `concepts` field names the concept of every table the unit
wrote ([routes.md](./routes.md#change-frames)). The frame reads its previous node, the written transition, and its
from-graph off `MovementSummary.newest_transition`, which a later migration or restart does not replace.

The replay branch before the lock, which today classifies a migration already landed at the key from the unlocked facts,
calls `visit_at` for that key. It runs only when the pre-lock probe finds the key already taken, so it is outside the
budgeted path.

### Worker verbs

The worker's slice models decode the same field names from the concept routes that they decode from `ChunkDetail` today.
Each verb's runner route fetches the concept routes it needs and merges their bodies before decoding, so the models do
not change. A refusal from any of its upstream calls is relayed as the detail call's refusal is today.

| Verb (daemon route)                    | Hub calls today                             | Hub calls after                                                                             |
| -------------------------------------- | ------------------------------------------- | ------------------------------------------------------------------------------------------- |
| `history` (`/api/leases/{id}/history`) | `GET /api/fleet/chunks/{id}`, 64 statements | `GET …/movement`, `GET …/bounces`, `GET …/asks` (for `resolutions`)                         |
| `asks` (`/api/leases/{id}/asks`)       | the same                                    | `GET …/asks`, `GET …/movement` (for node names)                                             |
| `notes` (`/api/leases/{id}/notes`)     | the same                                    | `GET …/asks` (resolutions), `GET …/movement` (requeues, restarts)                           |
| `artifacts --all-epochs`               | the same                                    | `GET …/artifact-history`                                                                    |
| runner-web chunk page (proxy)          | the same, passed through                    | `GET …/header` and, alongside it, the concept routes the hub web reads ([web.md](./web.md)) |
| `chunk_definitively_missing`           | the same, status code only                  | `GET …/header`, status code only                                                            |

```python
# runner/api/chunk_asks.py
def lease_asks(lease_id: str, proxies: HubProxies, ...) -> list[ChunkAskView]:
    lease = ...
    hub = proxies.named("asks")
    asks = hub.get(f"/api/fleet/chunks/{lease.chunk_id}/asks", chunk_id=lease.chunk_id)
    movement = hub.get(f"/api/fleet/chunks/{lease.chunk_id}/movement", chunk_id=lease.chunk_id)
    return rows(ChunkAsksSource.model_validate({**movement.json(), **asks.json()}))   # unchanged model
```

A runner older than this change keeps calling `GET /api/fleet/chunks/{id}`, which keeps serving the composed
`ChunkDetail` (`decision:chunk-domain-split/chunk-detail-retirement`).
