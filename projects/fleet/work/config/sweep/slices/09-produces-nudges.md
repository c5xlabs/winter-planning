---
name: produces-nudges
depends-on:
  - runner-node-defaults
code:
  - blizzard/src/blizzard/runner/lifecycle/judgement/exit_route.py::route_exit
  - blizzard/src/blizzard/runner/lifecycle/judgement/judgement.py
  - blizzard/src/blizzard/runner/store/internal/check_store.py
  - blizzard/src/blizzard/hub/domain/graph/model.py::NodeDoc
  - blizzard/src/blizzard/hub/api/node_steps.py::_node_config
  - blizzard/src/blizzard/wire/envelope.py::NodeConfig
---

# Produces nudges

Makes how many times a worker is reminded of an unmet `produces` before its verdict is asked a node key with a runner
default ([graph-nodes.md](../spec/graph-nodes.md) §Nudges and reruns). Delivers part of `product:constants-promoted` and
`engineering:node-default-chain`.

## Change

- `NodeDoc` parses `nudges` on a runner node, `>= 0`; `graph_nodes` gains a nullable column in one hub revision;
  `NodeConfig` carries it, optional, to the runner.
- `runner[].node_defaults.nudges`, a `session` `INTEGER`, default `1`. Each key is declared in `runner/config_keys.py`,
  parsed in `runner/host_config.py::_own_tables` onto `RunnerConfig`, projected in `settings_values()`, carried to
  `LoopConfig` by `LoopContextFactory.build`, exported to `contracts/config/host.json`, and given its account in
  `docs/deployment/runner-settings.md` (`engineering:knob-account`), with a change note.
- The check store records each nudge with an ordinal in one runner revision, and `nudges_fired` counts them;
  `route_exit` nudges while nudges are left.
- blizzard-mock's envelope parity includes the field (`bzh:wire-change-extends-mock`).

## Acceptance

- With `nudges` 0, 1, and 2, a worker exiting with `produces` unmet is nudged that many times, then asked for its
  verdict: `blizzard:unit-test-scoped`.
- Both revisions walk up and down: `blizzard:store-contract`.
- An envelope without the field resolves to the setting: `blizzard:unit-test-scoped`.
- The wire change is additive: `blizzard:openapi-drift`, `blizzard:compat`.
