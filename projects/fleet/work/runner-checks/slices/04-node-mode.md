---
name: node-mode
code:
  - blizzard-mock/src/blizzard_mock/mock_hub/domain/wire.py::NodeEnvelope
  - blizzard/src/blizzard/hub/domain/graph/model.py::NodeDoc
  - blizzard/src/blizzard/hub/domain/graph/validation.py::NodeCheck
  - blizzard/src/blizzard/hub/domain/graph/authoring.py::Reification
  - blizzard/src/blizzard/hub/store/internal/graph_store.py::NodeRow
  - blizzard/src/blizzard/wire/envelope.py::NodeConfig
---

# Represent shell nodes behind the mint boundary

Build [Domain and Mint boundary](../spec/graph.md) for `product:runner-modes` and `product:check-routing`.
`decision:runner-checks/activation` protects existing graphs under `engineering:mode-compatibility`.

## Change

- Extend the mock hub envelope and mock runner decoding together (`bzh:wire-change-extends-mock`).
- In `blizzard-context:/domain/graphs/nodes.md` state mode, omission, allowed fields, timeout default and temporary
  shell refusal. State choice rules in `graphs/edges.md` and report collisions in `graphs/declared-artifacts.md`
  alongside the validator cases below (`bzh:owed-claims-landed`).

- Regenerate the board client and add the graph contract note under `blizzard/changes/README.md`.

- Carry mode through loading, validation, canonical comparison, storage, graph inspection and node envelopes.
- Validate shell fields and implicit asset collisions. Keep production shell mint, reconciliation and installation
  refused while permitting isolated domain fixtures.

## Acceptance

- `blizzard:service-test-scoped` (pytest `tests/service/wire/test_shell_envelope.py`): round-trip old and shell envelope
  fixtures through the mock hub and runner client without minting a production shell graph.
- `blizzard:unit-test-scoped` (`tests/unit/hub/domain/graph/test_shell_node.py`): check the mode matrix, missing versus
  empty lists, invalid edges, prompt and session references, implicit graph asset collision and two independent shell
  report series.
- `blizzard:component-test-scoped` (`tests/component/hub/test_shell_node.py`,
  `src/blizzard/hub/store/migrations/tests/`): round-trip the new row and old pinned graphs through migration; omitted
  mode preserves inline checks, cwd, timeout and gated choices. All production mint paths refuse shell.
- `blizzard:compat` and `blizzard:openapi-drift`: optional view fields preserve existing consumers.
- `web:client-drift` and `blizzard:change-notes`: generated types and release note reflect the new fields.
