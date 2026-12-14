---
name: action-examples
depends-on:
  - epic:winter-rebrand/client-adoption
code:
  - blizzard/src/blizzard/runner/lifecycle/takeover.py::TakeoverCommand
---

# Check command hints against the installed roles

Use the [rendering rules](../spec.md#interfaces) and [syntax checks](../spec.md#flows) for `product:actionable-guidance`
and `engineering:example-accuracy`. Cite each release's shipped maintenance names, `winter-hubd` and `winter-runnerd`
only from the release that ships them under `decision:winter-rebrand/service-names`.

## Change

- Update authored board actions, takeover commands, diagnostics, help and guides. Preserve quoted operands, scope, host
  selection and the origin of historical commands.
- Add the Blizzard migration index and extend the context example checker to rendered hints and service examples.
- Include explicit hub and tenant in board actions. Ask for missing target information before rendering a command.

## Acceptance

- `fleet-cli:full` rejects unknown roles, options, missing operands and broken topic links without invoking handlers.
- `blizzard:ui-scoped` checks the rendered target and missing-target case. `fleet-cli:full` exercises the read-only
  example against a controlled hub with conflicting CLI defaults and confirms only the intended tenant is queried.
- `blizzard:docs-references` checks links to current and versioned maintenance guidance.
