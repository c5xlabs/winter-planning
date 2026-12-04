---
name: runner-node-defaults
code:
  - blizzard/src/blizzard/runner/loop/context.py::LoopConfig
  - blizzard/src/blizzard/runner/loop_wiring.py::LoopContextFactory
  - blizzard/src/blizzard/runner/lifecycle/judgement/checks.py::CheckPlan
  - blizzard/src/blizzard/runner/host_config.py::_own_tables
---

# Runner node defaults

Makes the runner's fallback retry budget and check timeout settings ([graph-nodes.md](../spec/graph-nodes.md) §The
default chain). Delivers the runner half of `engineering:node-default-chain` for the existing keys and part of
`product:constants-promoted`.

## Change

- `runner[].node_defaults.retries_max` (default `2`) and `runner[].node_defaults.checks_timeout_seconds` (default
  `600`), `session` `INTEGER` keys. Each key is declared in `runner/config_keys.py`, parsed in
  `runner/host_config.py::_own_tables` onto `RunnerConfig`, projected in `settings_values()`, carried to `LoopConfig` by
  `LoopContextFactory.build`, exported to `contracts/config/host.json`, and given its account in
  `docs/deployment/runner-settings.md` (`engineering:knob-account`), with a change note.
- `LoopConfig.default_retries_max`, unset by production today, is filled from the key; `CheckPlan.of` resolves the
  node's `checks_timeout`, then the setting, then the code default.
- A lease's retry budget is still frozen at mint.

## Acceptance

- For each key, one test shows the node value, the setting, and the code default winning: `blizzard:unit-test-scoped`.
- A lease minted before the default moves keeps its budget; the next mint takes the new one:
  `blizzard:component-test-scoped`.
- The keys are in the host contract: `blizzard:config-contract`, `blizzard:contract-drift`.
