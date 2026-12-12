---
name: runner-node-defaults
depends-on:
  - settings-reference
code:
  - blizzard/src/blizzard/runner/loop/context.py::LoopConfig
  - blizzard/src/blizzard/runner/loop_wiring.py::LoopContextFactory
  - blizzard/src/blizzard/runner/lifecycle/spawn.py::Spawner
  - blizzard/src/blizzard/runner/lifecycle/judgement/checks.py::CheckPlan
  - blizzard/src/blizzard/runner/host_config.py::_own_tables
  - blizzard/src/blizzard/runner/store/schema.py::lease_context
external: github:paul-gross/blizzard#2767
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
  `docs/deployment/runner-settings.md`, a row in the knob list, and a change note (`engineering:knob-account`).
- `LoopConfig.default_retries_max`, unset by production today, is filled from the key, and a lease's retry budget is
  still frozen at mint.
- `Spawner._mint` freezes the resolved check timeout in `lease_context.checks_timeout_seconds`, a nullable column in one
  runner revision; `CheckPlan.of` reads the frozen value, and resolves it as today for a lease minted before the column.
- The entries in `graph-node-keys.md` for `retries.max` and `checks_timeout` name the setting their node falls back to.
- blizzard-context states each fallback as a setting with today's default in `domain/graphs/nodes.md` (the 600-second
  check bound and the two retries) in the same change (`bzh:owed-claims-landed`).

## Acceptance

- For each key, one test shows the node value, the setting, and the default winning: `blizzard:unit-test-scoped`.
- A lease minted before the default moves keeps its budget and its check timeout; the next mint takes the new ones:
  `blizzard:component-test-scoped`.
- No code reference to `DEFAULT_RETRIES_MAX`, `DEFAULT_CHECK_TIMEOUT` remains, and comments and tests naming it are
  updated: `blizzard:typecheck`.
- The runner revision walks up and down: `blizzard:unit-test-scoped` on `test_migrations.py`; the store matches its
  schema: `blizzard:store-contract`, `blizzard:contract-drift`.
- The keys are in the host contract: `blizzard:config-contract`, `blizzard:contract-drift`.
- Each new key has its row and its account, and the knob list guard passes: `blizzard:docs-references`.
- The change note is present: `blizzard:change-notes`.
