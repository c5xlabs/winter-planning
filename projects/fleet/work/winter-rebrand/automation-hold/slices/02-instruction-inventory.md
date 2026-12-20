---
name: instruction-inventory
---

# Find callers and outstanding instructions

Build the [read-only inventory](../spec.md#data) for `product:outstanding-assignments`,
`product:winter-rebrand/client-adoption/worker-entry` and `engineering:instruction-inventory` under
`engineering:identity-boundary`.

## Change

- Report editable sources, rendered invocations, active and paused assignments, saved sessions and future graph
  selections separately. Include nested references and commands assembled as argument arrays.
- Include automatic destinations for a proposed same-name mint. Classify live, local and historical uses. Record
  unresolved references and disposition without writing to the hub.

## Acceptance

- `blizzard:service-test-scoped` resolves an old pinned graph after the default changes and reports inaccessible
  instructions as unresolved. A repeat changes no graph, lease, assignment or attempt.
- `blizzard:unit-test-scoped` distinguishes an offline driver from a live hook and excludes credential values.
- `blizzard:service-test-scoped` covers inherited and overridden follow-latest, entry fallback and explicit intent
  suppressing an automatic move, including on a held chunk.
