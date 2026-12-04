# Graph nodes

## Domain

### Node keys

```python
# hub/domain/graph/model.py — NodeDoc gains six optional keys. None means "not authored"; nothing is filled at mint.
@dataclass(frozen=True)
class NodeDoc:
    ...
    stuck_after: int | None          # hub node: cut-short turns in a row before it escalates       > 0
    park_poll_floor_seconds: int | None  # hub node, YAML `park_poll_floor`: shortest awaiting-merge poll  > 0
    action_timeout_seconds: int | None   # hub node, YAML `action_timeout`: bound on one action pass        > 0
    ci_reruns: int | None            # hub node: reruns of one inherited CI failure per head commit   >= 0
    nudges: int | None               # runner node: produces reminders per attempt                   >= 0
    time_limit_seconds: int | None   # runner node, YAML `time_limit`: wall-clock bound per attempt  > 0
```

`hub/domain/graph/validation.py` refuses each new key on the wrong node kind and outside its range. Existing keys keep
today's checks, so no graph that mints today is refused (`engineering:additive-only`). Unknown node keys stay ignored,
so an older hub drops a new key rather than refusing the graph.

### The default chain

```python
# engineering:node-default-chain — resolved where the value is used, never written into a mint.
def resolved(node_value: T | None, daemon_default: T) -> T:
    return node_value if node_value is not None else daemon_default


# hub: hub/domain/graph/node_defaults.py
@dataclass(frozen=True)
class HubNodeDefaults:            # from HubConfig.node_defaults, read from the pass's bound config
    bounce_cap: int = 5
    poll_interval: timedelta = timedelta(seconds=30)
    poll_timeout: timedelta = timedelta(hours=3)
    stuck_after: int = 3
    park_poll_floor: timedelta = timedelta(minutes=2)
    ci_reruns: int = 1
    action_timeout: timedelta = timedelta(seconds=300)  # action_pass_seconds


# runner: runner/loop/context.py — LoopConfig gains these, filled from RunnerConfig like every other field.
@dataclass(frozen=True)
class RunnerNodeDefaults:
    retries_max: int = 2
    checks_timeout_seconds: int = 600
    nudges: int = 1
    time_limit_seconds: int | None = None  # None: no limit
```

| Value                              | Resolved at                                                                                                             |
| ---------------------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| `bounce_cap`                       | `hub/delivery/hub_node.py::_bounce`                                                                                     |
| poll interval, timeout, park floor | `PollPolicy.of(node, defaults)`; `hub/domain/delivery/lines.py` builds it from defaults alone when no node is in hand   |
| `stuck_after`                      | `hub/domain/delivery/flows.py::is_stuck(outcomes, threshold)`, called from `flow_turn.py::_build` with the visit's node |
| `action_timeout`                   | `flow_turn.py::_pass` hands the node's bound to `ActionPassDriver.drive`; `ACTION_PASS_GRACE` is added as today         |
| `ci_reruns`                        | `hub/delivery/actions/landing/checks.py::failed_checks`, from the node the visit carries                                |
| `retries_max`                      | `runner/lifecycle/spawn.py::Spawner._mint` via `resolved_retries_max`; frozen on the lease as today                     |
| `checks_timeout`                   | `runner/lifecycle/judgement/checks.py::CheckPlan.of`                                                                    |
| `nudges`                           | `runner/lifecycle/judgement/exit_route.py::route_exit(..., nudges_left)`                                                |
| `time_limit`                       | `Spawner._mint`; frozen on the lease beside `retries_max`                                                               |

`VisitNode` (`hub/domain/actions/visit.py`) gains `ci_reruns: int`, resolved when the visit is built, so landing code
reads it without the graph.

### Nudges and reruns

```python
# runner/lifecycle/judgement/exit_route.py
def route_exit(..., produces_unmet: bool, nudges_left: int) -> ExitRoute:
    if produces_unmet and nudges_left > 0:
        return ExitRoute.NUDGE
    ...

# nudges_left = resolved nudges - checks.nudges_fired(lease_id, epoch); 0 restores "no nudge"


# hub/delivery/actions/landing/checks.py — one marker per rerun, numbered from 1.
def rerun_marker(repo: str, check: str, head_sha: str, ordinal: int) -> str: ...
# A failed inherited check is rerun while markers for (repo, check, head_sha) number fewer than ci_reruns.
# The existing marker name reads as ordinal 1, so a visit in flight across the upgrade never reruns twice.
```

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
(`decision:config/sweep/time-limit-spends-retry`). A taken-over or parked lease is skipped, as `reap_move` skips one
today. `over_limit` is judged before `stale`, so a lease that is both is reaped once, for its limit.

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
-- runner/store/schema.py::lease_context — the limit in force for the attempt, frozen at mint like retries_max.
ALTER TABLE lease_context ADD COLUMN time_limit_seconds INTEGER NULL;  -- NULL: no limit

-- runner/store/schema.py — nudge rows gain an ordinal; the existing row reads as ordinal 1.
-- record_nudge_fired(lease_id, epoch) inserts the next ordinal; nudges_fired(lease_id, epoch) -> int counts them.
```
