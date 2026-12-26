---
name: acts-on-hub-nodes
external: github:c5xlabs/winter-fleet#3081
code:
  - blizzard/src/winter_fleet/hub/domain/graph/validation.py::NodeCheck
  - blizzard/src/winter_fleet/hub/domain/graph/model.py::NodeDoc
  - blizzard/src/winter_fleet/hub/domain/graph/authoring.py::GraphMintService
  - blizzard/src/winter_fleet/hub/api/graphs.py::_node_view
  - blizzard/src/winter_fleet/hub/store/schema.py::graph_nodes
  - blizzard/src/winter_fleet/wire/envelope.py::NodeConfig
  - blizzard/src/winter_fleet/wire/graph.py::GraphNodeView
---

# Mark the steps that act on the hub

Adds the `acts_on_hub` key to a graph's nodes, the mint's refusals for it, and the flag the epic lands behind
(`decision:agent-access/one-flag`). Delivers the marking in `product:work-identity` and the graph half of
`engineering:hub-steps-apart`. Spec [Graph nodes](../spec.md#graph-nodes) and [Data](../spec.md#data).

## Change

- Declares `agent-access` in the flag registry, scope `fleet`, default off.
- A runner node in agent mode may set `acts_on_hub: true`. The mint refuses it on a hub node, a shell node, and a gate,
  and refuses a graph in which a node that acts on the hub can share a session with one that does not, by resuming it or
  a declared session.
- `graph_nodes.acts_on_hub` holds the value, false on every existing row. The graph's node view shows it, and
  `NodeConfig` carries it to the runner, as false while the flag is off.
- While the flag is off, minting such a graph succeeds with a warning that names the flag.
- The mock hub's envelope carries the same field (`bzh:wire-change-extends-mock`).
- Leaves every session as it is: no runner reads the field yet.

## Acceptance

- Each refusal names the node, and the pair that would share a session, directly or through a chain of resumes and
  declared sessions; a graph where every sharing node agrees mints (`blizzard:unit-test-scoped`).
- A minted node reads back with its value, a node minted before the migration reads false, and the envelope carries true
  only with the flag on (`blizzard:component-test-scoped`).
- The migration applies to a populated store of each supported database, and the store's contract file holds the column
  (`blizzard:postgres-migration-fixtures`, `blizzard:store-contract`).
- The wire and OpenAPI documents are regenerated, the change is additive, and the mock's envelope matches
  (`blizzard:contract-drift`, `blizzard:openapi-drift`, `blizzard:compat`, `blizzard-mock:unit-test-scoped`).
- The registry check accepts the flag (`blizzard:flag-lifecycle`).
