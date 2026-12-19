---
name: which-command
external: github:c5xlabs/winter#93
depends-on:
  - selection-view
  - offline-controls
  - checked-execution
code:
  - winter/crates/platform/src/cli.rs::command
  - winter/crates/platform/src/cli.rs::Request
  - winter/crates/platform/src/cli.rs::select_route
  - winter/crates/cli/src/main.rs::run
---

# Route management commands and return the selected path

Introduce `Request::Manage` with `winter which` for `product:component-path`, `engineering:selection-view` and
`engineering:checked-handoff`. The first read route establishes [Command grammar](../spec.md#command-grammar) and
[Replies and exits](../spec.md#replies-and-exits) without any setup effects.

## Change

- Register only `which <role>` and its help. Wire shared management capture, access validation, reply writing and
  capture errors in the binary and platform facade. Record the route and add its change note.
- Follow [Inspection and removal](../spec.md#inspection-and-removal): resolve the winner, hold the exact entry on the
  host cache and return the native path. Drop the guard; this is a lookup, not a lease.

## Acceptance

- Root and command help, valid roles, unknown roles, missing or extra tokens and `--winter=PATH` follow the grammar.
  Help and usage avoid capture; a real request captures once; capture and write failures exit `126` and `1`
  respectively: `winter:unit-test`.
- Only effective selection and hold are used. Empty roots remain empty, a masked invalid default does not block a pin,
  and neither installation nor execution is possible: `winter:component-test`.
- Offline and online, a non-UTF-8 cache home yields the exact executable bytes used for dispatch plus LF, without
  decoration. Unselected, missing, invalid, unusable and unreadable inputs exit `1` with stderr and empty stdout:
  `winter:service-test`.
- The new route keeps package boundaries and carries a valid note: `winter:architecture`, `winter:notes-check`.
