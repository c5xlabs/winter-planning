---
name: graphs-gardening-kinds
external: github:paul-gross/blizzard#2598
depends-on:
  - shell-people
code:
  - blizzard-mock/src/blizzard_mock/mock_data/domain/hub/garden_proposal_seed.py::compose_garden_proposal
---

# The graphs and gardening kinds

Builds the graphs and gardening kinds: their rows of spec [System](../spec/fixture-format.md#system) and
[Keys and references](../spec/fixture-format.md#keys-and-references), the graph comparison of
[Report](../spec/fixture-format.md#report), and the graph matching and write order of
[Flows](../spec/fixture-format.md#flows). It delivers `engineering:public-paths` for graphs, scopes, routines, and
cadences, and `engineering:bulk-apply` for garden proposals, and serves `product:fixture-modules` and
`product:fixture-reconcile`. Proposals are written through `shell-people`'s store writer, and a closure's `by` names a
person.

## Change

- A graphs fixture posts each graph whose name the tenant has no effective graph of through `POST /api/graphs`, one per
  request. A graph whose name exists is compared against the effective graph of that name and never posted again; a
  differing `definition_yaml` is reported unreconciled. A packaged graph is never posted; naming it lets references
  resolve.
- A gardening fixture's scopes, routines, and cadences go through a second `config apply`, after the graphs are posted.
- Garden proposals are written to the hub store in batches, with origin `routine-run`, in their routine's project, with
  their closure: passed, or accepted with an item outcome of minted or declined. `item_outcome` is required on an
  accepted closure and refused on a passed one. A proposal the env holds is compared like any other record.

## Acceptance

- A graphs fixture with a human-gated graph leaves that graph effective on the tenant; a second apply posts nothing, and
  the tenant holds one version of it (`blizzard-mock:e2e`).
- Applying a changed definition under the same name reports the definition unreconciled and posts no version.
- A gardening fixture whose routine runs a graph declared in the same apply applies in one run.
- Proposals open, passed, accepted and minted, and accepted and declined read through the hub's garden proposals API in
  those states.
- A proposal the env holds, declared with a different closure, is reported unreconciled naming `closure`, and nothing is
  written for it.
- Two prefixed copies hold distinct scopes, routines, cadences, and proposals, and share the packaged graphs.
- Writing N proposals takes one insert per table per batch, and posting N graphs takes N `POST /api/graphs` requests,
  one per graph, read by the round-trip counter (`blizzard-mock:unit-test-scoped`).
- An applied world passes `blizzard dev check-invariants`.
