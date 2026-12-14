---
name: worker-time-limit
depends-on:
  - settings-reference
  - runner-node-defaults
code:
  - blizzard/src/blizzard/runner/lifecycle/model.py::reap_move
  - blizzard/src/blizzard/runner/lifecycle/reap.py::ReapSweep
  - blizzard/src/blizzard/runner/lifecycle/attempt.py::Attempt
  - blizzard/src/blizzard/runner/lifecycle/spawn.py::Spawner
  - blizzard/src/blizzard/runner/store/schema.py::lease_context
  - blizzard/src/blizzard/hub/domain/graph/model.py::NodeDoc
  - blizzard/src/blizzard/wire/envelope.py::NodeConfig
  - blizzard/src/blizzard/wire/graph.py::GraphNodeView
external: github:paul-gross/blizzard#2769
---

# Worker time limit

Adds a wall-clock time limit on one attempt of a runner node ([graph-nodes.md](../spec/graph-nodes.md) §Worker time
limit). Delivers `engineering:worker-time-limit` and part of `product:constants-promoted`, shaped by
`decision:config/sweep/time-limit-spends-retry`.

## Change

- `NodeDoc` and `Node` carry `time_limit_seconds` on an agent runner node, `> 0`; validation refuses it on a hub node
  and, among the shell node's forbidden fields, on a `mode: shell` node; `graph_nodes` gains a nullable column in one
  hub revision; `GraphNodeView` returns it; `NodeConfig` carries it, optional.
- `runner[].node_defaults.time_limit_seconds`, a `session` `INTEGER`, unset by default. Each key is declared in
  `runner/config_keys.py`, parsed in `runner/host_config.py::_own_tables` onto `RunnerConfig`, projected in
  `settings_values()`, carried to `LoopConfig` by `LoopContextFactory.build`, exported to `contracts/config/host.json`,
  and given its account in `docs/deployment/runner-settings.md`, a row in the knob list, and a change note
  (`engineering:knob-account`).
- `Spawner._mint` freezes the resolved limit in `lease_context.time_limit_seconds`, a nullable column in one runner
  revision.
- `reap_move` returns a reap for a lease past its limit, judged after its unspawned and exited branches and before
  staleness, deferred under the reap brake as a stale reap is, and skipped for a taken-over or parked lease;
  `Attempt.fail` gains an optional `detail` and closes the lease `reaped`; the detail naming the limit rides the failure
  event and the `retries-exhausted` escalation's detail, not the closure.
- With no limit anywhere, reap is unchanged.
- blizzard-mock's envelope parity carries the field (`bzh:wire-change-extends-mock`).
- The key's account goes in `docs/deployment/graph-node-keys.md` with a row in the knob list, and
  `blizzard-context:/domain/` states it in the same change (`bzh:owed-claims-landed`).

## Acceptance

- A live, spawned lease past its limit with a fresh heartbeat is reaped on the first eligible tick (no takeover, park,
  or reap brake) and spends a retry; the last one escalates `retries-exhausted`: `blizzard:component-test-scoped` under
  the controlled clock.
- A taken-over lease and a parked lease past their limit are not reaped: `blizzard:component-test-scoped`.
- With no limit set, the existing reap tests pass unchanged: `blizzard:unit-test-scoped`.
- `time_limit_seconds` on a hub node or a `mode: shell` node is refused: `blizzard:unit-test-scoped`.
- Under the reap brake, a lease past its limit is deferred, not reaped: `blizzard:unit-test-scoped`.
- For `time_limit_seconds`, one test shows the node value winning, one the daemon default, and one the code default:
  `blizzard:unit-test-scoped`.
- A graph minted before the default moves runs with the moved default: `blizzard:component-test-scoped`.
- The mock's envelope matches blizzard's: `blizzard-mock:unit-test-scoped` on its wire parity test.
- The hub and runner revision walks up and down: `blizzard:component-test-scoped` on each revision's `<rev>_test.py` and
  the runner's `tests/component/runner/store/test_migrations.py`; the store matches its schema:
  `blizzard:store-contract`, `blizzard:contract-drift`.
- The graph view change is additive: `blizzard:openapi-drift`, `blizzard:compat`, `web:client-drift`.
- The keys are in the host contract: `blizzard:config-contract`, `blizzard:contract-drift`.
- Each new key has its row and its account, and the knob list guard passes: `blizzard:docs-references`.
- The change note is present: `blizzard:change-notes`.
