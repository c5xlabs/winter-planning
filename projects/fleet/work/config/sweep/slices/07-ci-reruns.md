---
name: ci-reruns
depends-on:
  - hub-node-defaults
code:
  - blizzard/src/blizzard/hub/delivery/actions/landing/checks.py::failed_checks
  - blizzard/src/blizzard/hub/delivery/actions/landing/checks.py::rerun_marker
  - blizzard/src/blizzard/hub/domain/actions/visit.py::VisitNode
  - blizzard/src/blizzard/hub/domain/graph/model.py::NodeDoc
---

# Inherited CI reruns

Makes how many times landing reruns a CI failure inherited from the base branch a node key with a hub default
([graph-nodes.md](../spec/graph-nodes.md) §Nudges and reruns). Delivers part of `product:constants-promoted` and
`engineering:node-default-chain`.

## Change

- `node_defaults.ci_reruns`, a `pass` `INTEGER`, default `1`, joins `HubNodeDefaults`. Each key is declared in
  `hub/config_keys.py`, parsed in `hub/config.py`, exported to `contracts/config/hub.json`, given a web settings catalog
  entry, and given its account in `docs/deployment/hub-settings.md` (`engineering:knob-account`), with a change note.
- `NodeDoc` parses `ci_reruns` on a hub node, `>= 0`; `graph_nodes` gains a nullable column in one hub revision;
  `GraphNodeView` returns it.
- `VisitNode` carries the resolved count. `rerun_marker` takes an ordinal, and a failed inherited check is rerun while
  its markers for the head commit number fewer than the count; today's marker reads as ordinal 1.
- `0` turns reruns off.

## Acceptance

- With `ci_reruns` 0, 1, and 3, landing reruns a failed inherited check that many times on one head commit, then treats
  it as failed: `blizzard:unit-test-scoped`.
- A visit whose single rerun marker predates the change does not rerun again at the default:
  `blizzard:unit-test-scoped`.
- The revision walks up and down: `blizzard:store-contract`.
- The key is in the hub contract and the catalog: `blizzard:config-contract`, `web:unit-test-scoped`.
