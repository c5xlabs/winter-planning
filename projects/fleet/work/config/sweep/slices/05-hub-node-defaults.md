---
name: hub-node-defaults
code:
  - blizzard/src/blizzard/hub/delivery/hub_node.py::_bounce
  - blizzard/src/blizzard/hub/domain/delivery/flows.py::PollPolicy
  - blizzard/src/blizzard/hub/domain/delivery/flows.py::is_stuck
  - blizzard/src/blizzard/hub/domain/delivery/lines.py
---

# Hub node defaults

Makes the hub's fallback defaults for node values settings, read through one chain
([graph-nodes.md](../spec/graph-nodes.md) §The default chain). Delivers the hub half of `engineering:node-default-chain`
for the existing keys and part of `product:constants-promoted`.

## Change

- `node_defaults.bounce_cap`, `node_defaults.poll_interval_seconds`, `node_defaults.poll_timeout_seconds`,
  `node_defaults.stuck_after`, and `node_defaults.park_poll_floor_seconds`, `pass` `INTEGER` keys. Each key is declared
  in `hub/config_keys.py`, parsed in `hub/config.py`, exported to `contracts/config/hub.json`, given a web settings
  catalog entry, and given its account in `docs/deployment/hub-settings.md` (`engineering:knob-account`), with a change
  note.
- `HubNodeDefaults` is read from the bound config, and `_bounce`, `PollPolicy.of`, `is_stuck`, and the node-less
  `PollPolicy` in `lines.py` resolve through it.
- No node key is added and no graph changes; a node's authored `bounce_cap`, `poll_interval`, and `poll_timeout` still
  win.

## Acceptance

- For `bounce_cap`, `poll_interval`, and `poll_timeout`, one test each shows the node value, then the setting, then the
  code default winning: `blizzard:unit-test-scoped`.
- A graph minted before a default moves runs with the moved default: `blizzard:component-test-scoped`.
- The keys are in the hub contract and the catalog: `blizzard:config-contract`, `web:unit-test-scoped`.

## Out of scope

- `stuck_after`, `park_poll_floor`, and `action_timeout` as node keys are `hub-node-keys`; `ci_reruns` is `ci-reruns`.
