---
name: hub-node-keys
depends-on:
  - hub-node-defaults
code:
  - blizzard/src/blizzard/hub/domain/graph/model.py::NodeDoc
  - blizzard/src/blizzard/hub/domain/graph/validation.py
  - blizzard/src/blizzard/hub/store/schema.py::graph_nodes
  - blizzard/src/blizzard/hub/delivery/flow_turn.py::TurnRunner
  - blizzard/src/blizzard/hub/delivery/action_pass.py::ActionPassDriver
  - blizzard/src/blizzard/wire/graph.py::GraphNodeView
---

# Hub node keys

Adds `stuck_after`, `park_poll_floor`, and `action_timeout` as keys a graph author writes on a hub node
([graph-nodes.md](../spec/graph-nodes.md) §Node keys). Delivers the per-node half of `product:constants-promoted` for
them and `engineering:node-default-chain`.

## Change

- `NodeDoc` parses the three keys; validation refuses them on a runner node and outside their ranges, and keeps today's
  checks on every other key (`engineering:additive-only`).
- `graph_nodes` gains three nullable columns in one hub revision with a working `downgrade()`.
- `is_stuck`, `PollPolicy.interval_for`, and the action pass resolve the node's value, then `node_defaults`, then the
  code default; `action_timeout` falls back to `action_pass_seconds`, and `ACTION_PASS_GRACE` is added as today.
- `GraphNodeView` returns the three keys and the existing `bounce_cap`, `poll_interval_seconds`, and
  `poll_timeout_seconds`, each `null` when not authored.
- The graph authoring docs describe each key, and `blizzard-context:/domain/` states them in the same change
  (`bzh:owed-claims-landed`).

## Acceptance

- For each key, one test shows the node value, the setting, and the code default winning: `blizzard:unit-test-scoped`.
- A graph authoring a key on the wrong node kind is refused, and every packaged graph still mints:
  `blizzard:unit-test-scoped`.
- The revision walks up and down and the store matches the schema: `blizzard:store-contract`,
  `blizzard:unit-test-scoped` on `test_migrations.py`.
- The graph view change is additive: `blizzard:openapi-drift`, `blizzard:compat`, `web:client-drift`.
