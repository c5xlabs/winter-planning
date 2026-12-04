---
name: worker-time-limit
depends-on:
  - runner-node-defaults
code:
  - blizzard/src/blizzard/runner/lifecycle/model.py::reap_move
  - blizzard/src/blizzard/runner/lifecycle/reap.py::ReapSweep
  - blizzard/src/blizzard/runner/lifecycle/spawn.py::Spawner
  - blizzard/src/blizzard/runner/store/schema.py
  - blizzard/src/blizzard/hub/domain/graph/model.py::NodeDoc
  - blizzard/src/blizzard/wire/envelope.py::NodeConfig
---

# Worker time limit

Adds a wall-clock time limit on one attempt of a runner node ([graph-nodes.md](../spec/graph-nodes.md) §Worker time
limit). Delivers `engineering:worker-time-limit` and part of `product:constants-promoted`, shaped by
`decision:config/sweep/time-limit-spends-retry`.

## Change

- `NodeDoc` parses `time_limit` on a runner node, `> 0`; `graph_nodes` gains a nullable column in one hub revision;
  `NodeConfig` carries `time_limit_seconds`, optional.
- `runner[].node_defaults.time_limit_seconds`, a `session` `INTEGER`, unset by default. Each key is declared in
  `runner/config_keys.py`, parsed in `runner/host_config.py::_own_tables` onto `RunnerConfig`, projected in
  `settings_values()`, carried to `LoopConfig` by `LoopContextFactory.build`, exported to `contracts/config/host.json`,
  and given its account in `docs/deployment/runner-settings.md` (`engineering:knob-account`), with a change note.
- `Spawner._mint` freezes the resolved limit in `lease_context.time_limit_seconds`, a nullable column in one runner
  revision.
- `reap_move` returns a reap for a lease past its limit, judged before staleness and skipped for a taken-over or parked
  lease; `Attempt.fail` closes it `reaped` with a detail naming the limit.
- With no limit anywhere, reap is unchanged.

## Acceptance

- A lease past its limit with a fresh heartbeat is reaped on the next tick and spends a retry; the last one escalates
  `retries-exhausted`: `blizzard:unit-test-scoped` under the controlled clock.
- A taken-over lease past its limit is not reaped: `blizzard:unit-test-scoped`.
- Both revisions walk up and down: `blizzard:store-contract`.
- The wire change is additive and the mock carries it: `blizzard:openapi-drift`, `blizzard:compat`.
