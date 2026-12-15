---
name: ci-reruns
depends-on:
  - settings-reference
  - hub-node-defaults
code:
  - blizzard/src/blizzard/hub/delivery/actions/landing/checks.py::failed_checks
  - blizzard/src/blizzard/hub/delivery/actions/landing/checks.py::rerun_marker
  - blizzard/src/blizzard/hub/domain/actions/visit.py::VisitNode
  - blizzard/src/blizzard/hub/domain/graph/model.py::NodeDoc
  - blizzard/src/blizzard/wire/graph.py::GraphNodeView
external: github:paul-gross/blizzard#2766
---

# Inherited CI reruns

Makes how many times landing reruns a CI failure inherited from the base branch a node key with a hub default
([graph-nodes.md](../spec/graph-nodes.md) §Nudges and reruns). Delivers part of `product:constants-promoted` and
`engineering:node-default-chain`.

## Change

- `node_defaults.ci_reruns`, a `pass` `INTEGER`, default `1`, joins `HubNodeDefaults`. Each key is declared in
  `hub/config_keys.py`, parsed in `hub/config.py`, exported to `contracts/config/hub.json`, and given a web settings
  catalog entry, its account in `docs/deployment/hub-settings.md`, a row in the knob list, and a change note
  (`engineering:knob-account`).
- `NodeDoc` and `Node` carry `ci_reruns` on a hub node, `>= 0`; validation refuses it on a runner node; `graph_nodes`
  gains a nullable column in one hub revision; `GraphNodeView` returns it.
- `VisitNode` carries the resolved count. `rerun_marker` takes an ordinal, and a failed inherited check is rerun while
  its markers for the head commit number fewer than the count; today's marker reads as ordinal 1.
- `0` turns reruns off.
- The key's account goes in `docs/deployment/graph-node-keys.md` with a row in the knob list, and
  `blizzard-context:/domain/` states it in the same change (`bzh:owed-claims-landed`).

## Acceptance

- With `ci_reruns` 0, 1, and 3, landing reruns a failed inherited check that many times on one head commit, then treats
  it as failed: `blizzard:unit-test-scoped`.
- A visit whose single rerun marker predates the change does not rerun again at the default:
  `blizzard:unit-test-scoped`.
- `ci_reruns` on a runner node is refused: `blizzard:unit-test-scoped`.
- For `ci_reruns`, one test shows the node value winning, one the daemon default, and one the code default:
  `blizzard:unit-test-scoped`.
- A graph minted before the default moves runs with the moved default: `blizzard:component-test-scoped`.
- The hub revision walks up and down: `blizzard:unit-test-scoped` on `test_migrations.py`; the store matches its schema:
  `blizzard:store-contract`, `blizzard:contract-drift`.
- The graph view change is additive: `blizzard:openapi-drift`, `blizzard:compat`, `web:client-drift`.
- The keys are in the hub contract: `blizzard:config-contract`, `blizzard:contract-drift`.
- The catalog covers exactly the hub's live keys: `web:unit-test-scoped` on `hub-settings-catalog.model.spec.ts`.
- Each new key has its row and its account, and the knob list guard passes: `blizzard:docs-references`.
- The change note is present: `blizzard:change-notes`.
