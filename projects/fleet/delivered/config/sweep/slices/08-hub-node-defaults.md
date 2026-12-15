---
name: hub-node-defaults
depends-on:
  - settings-reference
code:
  - blizzard/src/blizzard/hub/delivery/hub_node.py::HubNodeRouter
  - blizzard/src/blizzard/hub/domain/delivery/flows.py::PollPolicy
  - blizzard/src/blizzard/hub/domain/delivery/flows.py::is_stuck
  - blizzard/src/blizzard/hub/domain/delivery/lines.py::FlowLineFactory
  - blizzard/src/blizzard/hub/api/chunk_detail.py::_pending_view
  - blizzard/src/blizzard/hub/delivery/flow_turn.py::TurnRunner
external: github:paul-gross/blizzard#2764
---

# Hub node defaults

Makes the hub's fallback defaults for node values settings, read through one chain
([graph-nodes.md](../spec/graph-nodes.md) §The default chain). Delivers the hub half of `engineering:node-default-chain`
for the existing keys and part of `product:constants-promoted`, as `pass` keys by
`decision:config/sweep/hub-defaults-pass`.

## Change

- `node_defaults.bounce_cap`, `node_defaults.poll_interval_seconds`, `node_defaults.poll_timeout_seconds`,
  `node_defaults.stuck_after`, and `node_defaults.park_poll_floor_seconds`, `pass` `INTEGER` keys. Each key is declared
  in `hub/config_keys.py`, parsed in `hub/config.py`, exported to `contracts/config/hub.json`, and given a web settings
  catalog entry, its account in `docs/deployment/hub-settings.md`, a row in the knob list, and a change note
  (`engineering:knob-account`).
- `HubNodeDefaults` is built from the bound config with every field required. `HubNodeRouter._bounce`, `PollPolicy.of`
  at each caller (`flows.py`, `flow_turn.py`'s poll-timeout judgment, `hub/api/chunk_detail.py`, `lines.py`, whose
  node-less fallback builds from the defaults instead of `PollPolicy()`), `is_stuck`, and the stuck escalation text in
  `flow_turn.py` resolve through it.
- No node key is added and no graph changes; a node's authored `bounce_cap`, `poll_interval`, and `poll_timeout` still
  win.
- The entries in `graph-node-keys.md` for `bounce_cap`, `poll_interval`, and `poll_timeout` name the setting their node
  falls back to.
- blizzard-context states each value as a setting with today's default in `domain/artifacts/delivery.md` (the two-minute
  awaiting-merge floor) and `domain/operations.md` (the three cut-short turns) in the same change
  (`bzh:owed-claims-landed`).

## Acceptance

- For `bounce_cap`, `poll_interval`, and `poll_timeout`, one test each shows the node value, then the setting, then the
  default winning; for `stuck_after` and `park_poll_floor_seconds`, one test each shows the setting, then the default:
  `blizzard:unit-test-scoped`.
- The stuck escalation text names the configured threshold: `blizzard:unit-test-scoped`.
- A graph minted before a default moves runs with the moved default: `blizzard:component-test-scoped`.
- No code reference to `DEFAULT_BOUNCE_CAP`, `DEFAULT_POLL_INTERVAL`, `DEFAULT_POLL_TIMEOUT`, `STUCK_AFTER`,
  `PARK_POLL_FLOOR` remains, and comments and tests naming it are updated: `blizzard:typecheck`.
- The keys are in the hub contract: `blizzard:config-contract`, `blizzard:contract-drift`.
- The catalog covers exactly the hub's live keys: `web:unit-test-scoped` on `hub-settings-catalog.model.spec.ts`.
- Each new key has its row and its account, and the knob list guard passes: `blizzard:docs-references`.
- The change note is present: `blizzard:change-notes`.

## Out of scope

- `stuck_after`, `park_poll_floor_seconds`, and `action_timeout_seconds` as node keys are `hub-node-keys`; `ci_reruns`
  is `ci-reruns`.
