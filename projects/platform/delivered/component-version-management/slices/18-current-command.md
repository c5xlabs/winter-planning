---
name: current-command
external: github:c5xlabs/winter#99
depends-on:
  - first-launch
code:
  - winter/crates/platform/src/cli.rs::command
  - winter/crates/platform/src/cli.rs::select_route
  - winter/crates/cli/src/main.rs::run
---

# Explain the current selection for every role

Deliver `product:current-component` under `engineering:selection-view` through
[Inspection and removal](../spec.md#inspection-and-removal) and [Replies and exits](../spec.md#replies-and-exits).
Describe first online use only once ordinary dispatch implements it.

## Change

- Register `current` with help and an added note. Share one effective-only observation across roles. Inspect only
  selected entries, preserving source file and version.
- Render one row per role in order. Distinguish missing, unselected, invalid selection and invalid entry. Continue after
  errors and return aggregate failure.

## Acceptance

- Help works without capture. Surplus operands exit `2`. Missing and unselected rows succeed; invalid rows retain the
  diagnostic and exit `1` without suppressing later roles: `winter:unit-test`.
- A hidden malformed default never defeats a pin. Only selected versions are inspected; no default writer, installer,
  process or release client is used: `winter:component-test`.
- Online and offline, results agree with dispatch and local listing for pins, ancestor choices and first-run defaults.
  An empty tree remains empty and describes first online use; malformed input never suggests latest:
  `winter:service-test`.
- The command note passes `winter:notes-check`.
