---
name: hub-node-keys
depends-on:
  - settings-reference
  - hub-node-defaults
code:
  - blizzard/src/blizzard/hub/domain/graph/model.py::NodeDoc
  - blizzard/src/blizzard/hub/domain/graph/model.py::Node
  - blizzard/src/blizzard/hub/domain/graph/validation.py::Validator
  - blizzard/src/blizzard/hub/store/schema.py::graph_nodes
  - blizzard/src/blizzard/hub/delivery/flow_turn.py::TurnRunner
  - blizzard/src/blizzard/hub/delivery/action_pass.py::ActionPassDriver
  - blizzard/src/blizzard/wire/graph.py::GraphNodeView
external: github:paul-gross/blizzard#2765
---

# Hub node keys

Adds `stuck_after`, `park_poll_floor_seconds`, and `action_timeout_seconds` as keys a graph author writes on a hub node
([graph-nodes.md](../spec/graph-nodes.md) §Node keys). Delivers the per-node half of `product:constants-promoted` for
them and `engineering:node-default-chain`.

## Change

- `NodeDoc` and the minted `Node` carry the three keys; validation refuses them on a runner node and outside their
  ranges, and keeps today's checks on every other key (`engineering:additive-only`).
- `graph_nodes` gains three nullable columns in one hub revision with a working `downgrade()`.
- `is_stuck`, `PollPolicy.interval_for`, and the action pass resolve the node's value, then `node_defaults`, then the
  default; `action_timeout_seconds` falls back to `action_pass_seconds`, and `ACTION_PASS_GRACE` is added as today.
- `GraphNodeView` returns the three keys and the existing `bounce_cap`, `poll_interval_seconds`, and
  `poll_timeout_seconds`, each `null` when not authored.
- Each key's account goes in `docs/deployment/graph-node-keys.md` with a row in the knob list, and
  `blizzard-context:/domain/` states it in the same change (`bzh:owed-claims-landed`).

## Acceptance

- For each key, one test shows the node value, the setting, and the default winning: `blizzard:unit-test-scoped`.
- A graph authoring a key on the wrong node kind is refused, and every packaged graph still mints:
  `blizzard:unit-test-scoped`.
- The hub revision walks up and down: `blizzard:unit-test-scoped` on `test_migrations.py`; the store matches its schema:
  `blizzard:store-contract`, `blizzard:contract-drift`.
- The graph view change is additive: `blizzard:openapi-drift`, `blizzard:compat`, `web:client-drift`.
- Each new key has its row and its account, and the knob list guard passes: `blizzard:docs-references`.
- The change note is present: `blizzard:change-notes`.
