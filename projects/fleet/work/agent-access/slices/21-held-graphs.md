---
name: held-graphs
external: github:c5xlabs/winter-fleet#3145
depends-on:
  - run-as-cadences
  - held-chunks
code:
  - blizzard/src/winter_fleet/hub/domain/graph/authoring.py::GraphMintService
  - blizzard/src/winter_fleet/hub/domain/graph/lifecycle.py::GraphLifecycleService
  - blizzard/src/winter_fleet/hub/api/graphs.py::patch_graph
---

# Hold changes to a graph to the reach of its work

Extends the condition to the graphs that work with access can reach, since a new version changes what its agents are
told. Delivers `product:edits-held-to-reach` for graphs. Spec
[Changing work that holds access](../spec.md#changing-work-that-holds-access).

## Change

- Minting, enabling, and retiring a graph, its follow-latest, and the tenant's default graph and follow-latest need
  `covers` for every chunk and cadence that is not a builder and can reach the name, when the version before or after
  the act acts on the hub.
- A name is reached by being pinned, by being what a cadence's routine runs, or through the edges of one that is.
- Other graphs are minted and changed as today.

## Acceptance

- The names a chunk or cadence can reach include those several edges away, and no others (`blizzard:unit-test-scoped`).
- Someone with `graph:edit` and less than the cadence's grant is refused each of the acts on a graph it reaches,
  including a version that takes `acts_on_hub` away, and allowed them on one it does not
  (`blizzard:component-test-scoped`).
- A refused mint writes no version (`blizzard:component-test-scoped`).
