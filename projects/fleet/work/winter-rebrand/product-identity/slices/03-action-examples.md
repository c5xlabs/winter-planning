---
name: action-examples
depends-on:
  - board-action-targets
  - epic:winter-rebrand/client-adoption
code:
  - blizzard/src/blizzard/runner/lifecycle/takeover.py::TakeoverCommand
  - blizzard/projects/runner-cli/src/operator.rs::client
---

# Check command hints against the installed roles

Use the remaining [rendering rules](../spec.md#interfaces) and the [syntax checks](../spec.md#flows) for
`product:actionable-guidance` and `engineering:example-accuracy`. Cite each release's shipped maintenance names,
`winter-hubd` and `winter-runnerd` only from the release that ships them under `decision:winter-rebrand/service-names`.

## Change

- Update takeover commands, the missing-daemon diagnostic, help and guides. Preserve quoted operands, scope, host
  selection and the origin of peer-supplied and historical commands. `winter runner start` is offered only to clear a
  pause.
- Add the Blizzard migration index and extend the context example checker to rendered hints from both packaged apps and
  to service examples.

## Acceptance

- `fleet-cli:full` rejects unknown roles, options, missing operands and broken topic links without invoking handlers.
- `fleet-cli:full` exercises the read-only board example against a controlled hub with conflicting CLI defaults and
  confirms only the intended tenant is queried.
- `blizzard:docs-references` checks service examples against the named release's command tree, rejecting a service
  spelling that release does not ship, links to current and versioned maintenance guidance, and the migration index's
  mapping of Blizzard, `blizzard hub` and `blizzard runner` to their replacements.
