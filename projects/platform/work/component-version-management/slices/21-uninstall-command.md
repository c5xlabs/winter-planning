---
name: uninstall-command
external: github:c5xlabs/winter#102
depends-on:
  - retire-entry
  - use-command
code:
  - winter/crates/platform/src/cli.rs::command
  - winter/crates/platform/src/cli.rs::select_route
  - winter/crates/cli/src/main.rs::Host
  - winter/crates/cli/src/main.rs::run
---

# Protect selections when uninstalling an exact release

Deliver `product:remove-component-version` and `engineering:cache-retirement` through
[Inspection and removal](../spec.md#inspection-and-removal).
`decision:component-version-management/uninstall-protection` requires checking both the winner and the independent
default, including when the release is absent.

## Change

- Register `uninstall <role> <version>` with help and a note. Bind retirement on the existing cache and reuse the host's
  locked default reader. Record the removal write boundary.
- Begin retirement, then read a fresh locked view. Refuse on either error or protection. Report each source and the
  appropriate local edit or default-clear instruction.
- Detach only an unprotected target, release configuration before cleanup and render the outcome under
  [Replies and exits](../spec.md#replies-and-exits). Never edit a selection or consult a release source.

## Acceptance

- Bad roles, aliases, extra operands and `--force` exit `2`. Protection distinguishes current, default, both and
  neither, and names all protecting files and remedies: `winter:unit-test`.
- A changed selection before the locked read protects the release. A failed lock or unreadable file cannot detach. The
  configuration lock is gone at cleanup; pending cleanup reports its path and exits `1`: `winter:component-test`.
- A pin and a different default each block removal, even for a missing entry. An unprotected exact release alone
  disappears; repeating the command yields `already-absent` and exit `0`. Selection bytes, other roles, targets and
  versions survive, including offline: `winter:service-test`.
- The new effect preserves package boundaries and the command note is valid: `winter:architecture`,
  `winter:notes-check`.
