---
name: produces-nudges
depends-on:
  - settings-reference
  - runner-node-defaults
code:
  - blizzard/src/blizzard/runner/lifecycle/judgement/exit_route.py::route_exit
  - blizzard/src/blizzard/runner/lifecycle/judgement/judgement.py::Judgement
  - blizzard/src/blizzard/runner/store/internal/lease_liveness_store.py::LeaseLivenessStore.lease_generation
  - blizzard/src/blizzard/runner/lifecycle/spawn.py::Spawner
  - blizzard/src/blizzard/runner/store/internal/check_store.py::CheckStore
  - blizzard/src/blizzard/runner/store/internal/invariants.py::NudgeAtMostOnce
  - blizzard/src/blizzard/runner/store/schema.py::nudge_facts
  - blizzard/src/blizzard/hub/domain/graph/model.py::NodeDoc
  - blizzard/src/blizzard/hub/api/node_steps.py::_node_config
  - blizzard/src/blizzard/wire/envelope.py::NodeConfig
  - blizzard/src/blizzard/wire/graph.py::GraphNodeView
external: github:paul-gross/blizzard#2768
---

# Produces nudges

Makes how many times a worker is reminded of an unmet `produces` before its verdict is asked a node key with a runner
default ([graph-nodes.md](../spec/graph-nodes.md) §Nudges and reruns). Delivers part of `product:constants-promoted` and
`engineering:node-default-chain`.

## Change

- `NodeDoc` and `Node` carry `nudges` on a runner node, `>= 0`; validation refuses it on a hub node; `graph_nodes` gains
  a nullable column in one hub revision; `GraphNodeView` returns it; `NodeConfig` carries it, optional, to the runner.
- `runner[].node_defaults.nudges`, a `session` `INTEGER`, default `1`. Each key is declared in `runner/config_keys.py`,
  parsed in `runner/host_config.py::_own_tables` onto `RunnerConfig`, projected in `settings_values()`, carried to
  `LoopConfig` by `LoopContextFactory.build`, exported to `contracts/config/host.json`, and given its account in
  `docs/deployment/runner-settings.md`, a row in the knob list, and a change note (`engineering:knob-account`).
- `Spawner._mint` freezes the resolved count in `lease_context.nudges`, and `nudge_facts` gains a nullable
  `exit_generation`, both in one runner revision.
- `Judgement` checks the exited worker's durable spawn generation before routing. `record_nudge_fired` is idempotent on
  `(lease, epoch, exit_generation)` and commits before resume. A recorded exit or legacy NULL goes to elicitation
  ([graph-nodes.md](../spec/graph-nodes.md) §Nudges and reruns).
- `NudgeAtMostOnce` becomes `runner:nudges-within-budget`, one fact per exited generation and the total per
  `(lease, epoch)` never exceeding the frozen count, with its test; blizzard-context's crash-correctness note for the
  nudge says the same in the same change (`bzh:owed-claims-landed`).
- blizzard-mock's envelope parity carries the field (`bzh:wire-change-extends-mock`).
- The key's account goes in `docs/deployment/graph-node-keys.md` with a row in the knob list, and
  `blizzard-context:/domain/` states it in the same change (`bzh:owed-claims-landed`).

## Acceptance

- With `nudges` 0, 1, and 2, a worker exiting with `produces` unmet is nudged that many times, then asked for its
  verdict: `blizzard:unit-test-scoped`.
- An envelope without the field resolves to the setting, and `nudges` on a hub node is refused:
  `blizzard:unit-test-scoped`.
- With budget two, recovery after the first fact but before resume judges the same exit without another resume or spend.
  A later recorded spawn's exit can spend the second nudge. A legacy NULL fact suppresses another resume. The invariant
  holds: `blizzard:component-test-scoped` on `test_nudge.py` and `test_invariants.py`.
- `nudge.after-fired-fact.before-resume` still recovers with one landing at the default: `blizzard:crash-sweep`.
- For `nudges`, one test shows the node value winning, one the daemon default, and one the code default:
  `blizzard:unit-test-scoped`.
- A graph minted before the default moves runs with the moved default: `blizzard:component-test-scoped`.
- The mock's envelope matches blizzard's: `blizzard-mock:unit-test-scoped` on its wire parity test.
- The hub and runner revision walks up and down: `blizzard:unit-test-scoped` on `test_migrations.py`; the store matches
  its schema: `blizzard:store-contract`, `blizzard:contract-drift`.
- The graph view change is additive: `blizzard:openapi-drift`, `blizzard:compat`, `web:client-drift`.
- The keys are in the host contract: `blizzard:config-contract`, `blizzard:contract-drift`.
- Each new key has its row and its account, and the knob list guard passes: `blizzard:docs-references`.
- The change note is present: `blizzard:change-notes`.
