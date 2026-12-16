---
name: run-command
external: github:c5xlabs/winter#96
depends-on:
  - release-resolution
  - which-command
code:
  - winter/crates/platform/src/cli.rs::select_route
  - winter/crates/platform/src/cli.rs::dispatch_failure_reply
  - winter/crates/platform/src/dispatch.rs::SelectionSource
  - winter/crates/cli/src/main.rs::run
  - winter/crates/cli/src/main.rs::Announcing
---

# Run an exact release with a native argument tail

Deliver `product:one-off-version` and `product:offline-components` through [Command grammar](../spec.md#command-grammar)
and [Exact installation and launch](../spec.md#exact-installation-and-launch). `engineering:checked-handoff` requires
the same guarded replacement as ordinary dispatch without consulting any selection.

## Change

- Add `run <role> <version> -- [<args>...]`, command help and a note. Parse only the prefix before the delimiter.
- Add `SelectionSource::Argument` and update file accessors and callers for a source without a file. Render it as
  `command line` where a source is needed.
- Call `ensure_ready` with the exact source and the requested version. Pass the native tail to the shared prepared
  handoff. Emit no install rows and save no selection.

## Acceptance

- Only command help may omit the delimiter. Reject aliases, missing operands and overrides with exit `2`; preserve an
  empty tail, non-UTF-8 tokens, repeated `--`, `--help` and `--offline` after the delimiter: `winter:unit-test`.
- No selection, catalog or default port is consulted. A failed exact acquisition or handoff cannot run another release
  or retry replacement: `winter:component-test`.
- A committed fetch warning appears once on stderr before replacement, with no install row. A failed notice write stops
  handoff: `winter:unit-test`.
- Against conflicting or invalid selections and against empty homes, the built command runs the requested release. A
  cache hit makes no request; a miss verifies exactly that release online or exits `127` with an install hint offline.
  Selection bytes and absence survive success and failure: `winter:service-test`.
- With a valid or malformed repository override, an online miss fetches the official build. An offline run with the
  reported rehearsal home executes the fork's recorder or fails on absence without falling back to another home:
  `winter:service-test`.
- The recorder observes `winter <role>`, original argument bytes, cwd, streams, process identity and no leaked setup
  descriptors. Output, exit and signal behaviour match direct dispatch: `winter:service-test`.
- The new command note passes `winter:notes-check`.
