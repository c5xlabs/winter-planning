# Graph nodes

## Domain

### Node keys

```python
# hub/domain/graph/model.py — NodeDoc and the minted Node (which delivery reads) gain six optional keys.
# None means "not authored"; nothing is filled at mint.
@dataclass(frozen=True)
class NodeDoc:
    ...
    stuck_after: int | None              # hub node: cut-short turns in a row before it escalates       > 0
    park_poll_floor_seconds: int | None  # hub node: shortest awaiting-merge poll                         > 0
    action_timeout_seconds: int | None   # hub node: bound on one action pass                            > 0
    ci_reruns: int | None                # hub node: reruns of one inherited CI failure per head commit   >= 0
    nudges: int | None                   # runner node: produces reminders per attempt                   >= 0
    time_limit_seconds: int | None       # runner node: wall-clock bound per attempt                     > 0
```

The YAML key is the field name (`engineering:unit-suffix`); the existing `poll_interval`, `poll_timeout`, and
`checks_timeout` keys keep their spelling.

`hub/domain/graph/validation.py` refuses each new key on the wrong node kind and outside its range. Existing keys keep
today's checks, so no graph that mints today is refused (`engineering:additive-only`), except one that already carries a
new key's name on the wrong node kind, where it meant nothing. Unknown node keys stay ignored, so an older hub drops a
new key rather than refusing the graph.

### The default chain

```python
# engineering:node-default-chain — resolved where the value is used, never written into a mint.
def resolved(node_value: T | None, daemon_default: T) -> T:
    return node_value if node_value is not None else daemon_default


# hub: hub/domain/graph/node_defaults.py. Every field is required: it is built from the pass's bound config, whose
# registry declaration is the default's one home (engineering:one-read-path).
@dataclass(frozen=True)
class HubNodeDefaults:
    bounce_cap: int
    poll_interval: timedelta
    poll_timeout: timedelta
    stuck_after: int
    park_poll_floor: timedelta
    ci_reruns: int
    action_timeout: timedelta  # action_pass_seconds


# runner: runner/loop/context.py — LoopConfig gains these, filled from RunnerConfig like every other field.
@dataclass(frozen=True)
class RunnerNodeDefaults:
    retries_max: int
    checks_timeout_seconds: int
    nudges: int
    time_limit_seconds: int | None  # None: no limit
```

| Value                              | Resolved at                                                                                                                                                                                                                                                                                     |
| ---------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `bounce_cap`                       | `hub/delivery/hub_node.py::HubNodeRouter._bounce`                                                                                                                                                                                                                                               |
| poll interval, timeout, park floor | `PollPolicy.of(node, defaults)`, at each of its callers (`hub/domain/delivery/flows.py`, `hub/delivery/flow_turn.py`'s poll-timeout judgment, `hub/api/chunk_detail.py`, `hub/domain/delivery/lines.py`); `lines.py`'s node-less fallback builds it from the defaults instead of `PollPolicy()` |
| `stuck_after`                      | `hub/domain/delivery/flows.py::is_stuck(outcomes, threshold)`, called from `flow_turn.py::_build` with the visit's node; the escalation text in `flow_turn.py` names the same value                                                                                                             |
| `action_timeout_seconds`           | `flow_turn.py::_pass` hands the node's bound to `ActionPassDriver.drive`, and the escalation text names that bound; `ACTION_PASS_GRACE` is added as today                                                                                                                                       |
| `ci_reruns`                        | `hub/delivery/actions/landing/checks.py::failed_checks`, from the node the visit carries                                                                                                                                                                                                        |
| `retries_max`                      | `runner/lifecycle/spawn.py::Spawner._mint` via `resolved_retries_max`; frozen on the lease as today                                                                                                                                                                                             |
| `checks_timeout`                   | `Spawner._mint`; frozen on the lease, and `CheckPlan.of` reads the frozen value                                                                                                                                                                                                                 |
| `nudges`                           | `Spawner._mint`; frozen on the lease, and `route_exit(..., nudges_left)` reads the frozen value                                                                                                                                                                                                 |
| `time_limit_seconds`               | `Spawner._mint`; frozen on the lease, and the reap step reads the frozen value                                                                                                                                                                                                                  |

The four runner values are `session` keys, so each is frozen on the lease at mint: a running attempt keeps what it
launched with. A lease minted before its column existed reads NULL and resolves the value as today.

`VisitNode` (`hub/domain/actions/visit.py`) gains `ci_reruns: int`, resolved when the visit is built, so landing code
reads it without the graph.

### Nudges and reruns

```python
# runner/lifecycle/judgement/exit_route.py
def route_exit(..., produces_unmet: bool, nudges_left: int) -> ExitRoute:
    if produces_unmet and nudges_left > 0:
        return ExitRoute.NUDGE
    ...

# runner/store/internal/check_store.py — one fact per exited worker generation, not per pass through judgement.
def record_nudge_fired(*, lease_id: str, epoch: int, exit_generation: int, at: datetime) -> None: ...
def nudged_generations(lease_id: str, epoch: int) -> frozenset[int | None]: ...


# hub/delivery/actions/landing/checks.py — one marker per rerun, numbered from 1.
def rerun_marker(repo: str, check: str, head_sha: str, ordinal: int) -> str: ...
# A failed inherited check is rerun while markers for (repo, check, head_sha) number fewer than ci_reruns.
# The existing marker name reads as ordinal 1, so a visit in flight across the upgrade never reruns twice.
```

`Judgement._enter` reads the exited worker's `lease_generation(lease_id)` (the durable spawn count, not
`Spawner.generation`, which names the next start). For this lease and epoch, `nudges_left` is zero if that generation
already has a fact or a legacy NULL fact exists; otherwise it is the frozen budget minus the number of facts.
`Judgement._nudge` records the exit generation idempotently before the resume, at the existing crash boundary.

On recovery the same exit goes straight to verdict elicitation, even with budget left. Only a later `record_spawn`
advances the generation and makes a subsequent exit eligible. Unrelated wakes advance the generation without spending a
nudge. `runner:nudges-within-budget` replaces `runner:nudge-at-most-once`: no duplicate generation per lease and epoch,
and the fact count never exceeds the frozen budget (one for a legacy lease).

## Flows

### Worker time limit

```mermaid
sequenceDiagram
    participant R as ReapSweep (each tick)
    participant M as reap_move
    participant A as Attempt.fail
    R->>M: lease, alive, stale, over_limit
    Note over M: over_limit = time_limit_seconds is not None<br/>and now - lease.created_at > time_limit_seconds
    M-->>R: REAP_OVER_LIMIT (or DEFER under the brake, SKIP if taken over or parked)
    R->>A: fail(reason=REAPED, via="time limit", detail="time limit 5400 s")
    A-->>R: RETRY, or close_escalated(RETRIES_EXHAUSTED) once the budget is spent
```

Measured on the wall clock from the attempt's lease mint; heartbeats do not reset it
(`decision:config/sweep/time-limit-spends-retry`). `reap_move` judges `over_limit` after its unspawned and exited
branches and before `stale`, so a lease that is both over its limit and stale is reaped once, for its limit. A
taken-over or parked lease is skipped, as `reap_move` skips one today. `Attempt.fail` (`runner/lifecycle/attempt.py`)
gains an optional `detail`. The closure itself carries no detail: the limit rides the `attempt-failed` or `worker-lost`
event's message and detail payload, and the `retries-exhausted` escalation's detail string.

A `mode: shell` node refuses the key as well as a hub node does: a shell lease is judged by its shell phase before any
limit could apply, so the key would mint and do nothing. It joins the shell node's forbidden fields.

## Interfaces

```python
# wire/envelope.py — NodeConfig, both optional, read by runners that know them and ignored by older ones.
class NodeConfig(WireModel):
    ...
    nudges: int | None = None
    time_limit_seconds: int | None = None
```

`wire/graph.py::GraphNodeView` gains the six node keys and `bounce_cap`, `poll_interval_seconds`,
`poll_timeout_seconds`, which it lacks today, each `None` when not authored. Both changes are additive under
`docs/versioning.md`; the envelope change extends blizzard-mock's envelope parity (`bzh:wire-change-extends-mock`).

Each node key's account is in `docs/deployment/graph-node-keys.md` (`engineering:knob-account`).

## Data

### Hub store

```sql
-- hub/store/schema.py::graph_nodes — nullable, so every minted row reads NULL and takes the default.
ALTER TABLE graph_nodes ADD COLUMN stuck_after INTEGER NULL;
ALTER TABLE graph_nodes ADD COLUMN park_poll_floor_seconds INTEGER NULL;
ALTER TABLE graph_nodes ADD COLUMN action_timeout_seconds INTEGER NULL;
ALTER TABLE graph_nodes ADD COLUMN ci_reruns INTEGER NULL;
ALTER TABLE graph_nodes ADD COLUMN nudges INTEGER NULL;
ALTER TABLE graph_nodes ADD COLUMN time_limit_seconds INTEGER NULL;
```

Each column lands in the revision of the slice that adds its key, with a working `downgrade()`.

### Runner store

```sql
-- runner/store/schema.py::nudge_facts — a legacy NULL spends the old lease's only nudge.
ALTER TABLE nudge_facts ADD COLUMN exit_generation INTEGER NULL;

-- runner/store/schema.py::lease_context — the values in force for the attempt, frozen at mint like retries_max.
ALTER TABLE lease_context ADD COLUMN checks_timeout_seconds INTEGER NULL;
ALTER TABLE lease_context ADD COLUMN nudges INTEGER NULL;
ALTER TABLE lease_context ADD COLUMN time_limit_seconds INTEGER NULL;  -- NULL on a new lease: no limit
```

Each column lands in the revision of the slice that freezes its value, with a working `downgrade()`.
