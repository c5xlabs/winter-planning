# Winter names in traces

For `epic:winter-rebrand/trace-names`.

## Follow traces across the rename (product:trace-names)

An operator reading Fleet's traces finds the same spans under Winter names after the upgrade, which renames them in one
break under `decision:winter-rebrand/trace-break`.

Acceptance:

- The upgrade note maps each previous trace service and attribute name to its replacement, so the operator can update
  saved queries, boards and triggers.
- After the upgrade, a span carries Winter names only, never both spellings.
