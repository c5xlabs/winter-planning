---
name: authoring-guidance
depends-on: [enable-mint]
---

# Document reusable verification graphs

Teach `product:runner-modes`, `product:link-checks`, `product:changed-repositories` and `product:output-tail` from
[graph Domain](../spec/graph.md#domain) and [execution](../spec/execution.md), preserving the distinction from inline
checks in `engineering:mode-compatibility`.

## Change

- Update operator guidance using the landed domain statements for mode selection, effective definitions, captured bases,
  skipped checks, reports and runner eligibility.
- Supply a working example with explicit pass and repair edges and a command that prints its summary last. Keep optional
  hooks outside the example per `decision:runner-checks/hooks`.

## Acceptance

- `blizzard:component-test-scoped` (`tests/component/test_shell_example.py`): load the documented graph and validate its
  targets and asset references.
- `blizzard:docs-references` and `blizzard:markdown-format`: check operator references and formatting.
- `blizzard-context:reference-lint` and `blizzard-context:manual-cold-eval`: a reader can distinguish inline commands
  from named checks and predict the empty and failure routes.
