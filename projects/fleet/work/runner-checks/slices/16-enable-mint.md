---
name: enable-mint
depends-on: [setup-editor, accept-report, dispatch-shell, board-evidence]
code:
  - blizzard/src/blizzard/hub/domain/graph/validation.py::Validator
  - blizzard/src/blizzard/hub/domain/graph/authoring.py::GraphMintService
---

# Admit complete shell graphs

Remove the temporary [Mint boundary](../spec/graph.md#mint-boundary) under `decision:runner-checks/activation`. This
activates `product:runner-modes` while retaining `engineering:mode-compatibility`.

## Change

- Remove the temporary refusal from `blizzard-context:/domain/graphs/nodes.md` alongside the successful mint service
  proof, preserving permanent validation rules.

- Accept valid shell nodes on all graph authoring paths without a live runner or a matching project definition.
- Retain graph validation, permanent skew checks and legacy inline behavior. Include the operator change note under
  `blizzard/docs/versioning.md`.

## Acceptance

- `blizzard:service-test-scoped` (`service-fleet`, `service/fleet/shell-mint.spec.ts`): mint and inspect a shell graph
  with an empty selection and no eligible runner; confirm incompatible claims fail and a capable runner can take the
  route.
- `blizzard:component-test-scoped` (`tests/component/hub/domain/graph/test_shell_activation.py`): installation and
  reconciliation use the same rules; invalid modes and collisions still fail, old graphs neither remint nor reinterpret
  commands.
- `blizzard:compat` and `blizzard:change-notes`: verify additive release surfaces and the activation note.
- `blizzard:crash-sweep`: require every registered shell window to be reached and recovered before activation lands,
  including windows outside the CI subset. Each selected command launches at most once per attempt. A pre-buffer retry
  requires proven cleanup and a new epoch; trees never overlap. No rerun after buffering or duplicate disposition or
  accepted artifact is allowed.
