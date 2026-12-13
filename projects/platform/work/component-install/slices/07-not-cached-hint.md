---
name: not-cached-hint
depends-on:
  - install-command
code:
  - winter/crates/platform/src/cli.rs::dispatch_failure_reply
external: github:c5xlabs/winter#70
---

# Name the install command when a release is not cached

Extend the dispatch `NotCached` reply with the second line [Interfaces](../spec.md#interfaces) gives, delivering the
hint of `product:explain-install-failure`. It lands after `install-command`, so it never names a command that does not
exist.

## Change

- `dispatch_failure_reply` follows the existing `NotCached` line with the hint line of the Interfaces section, naming
  the selection's role and version; the exit code stays `127`.
- Add a `changed` change note under `changes/unreleased/`.

## Acceptance

- The `NotCached` reply is exactly the two lines, exit `127`: `winter:unit-test`.
- The built `winter` dispatching an uncached selection prints the hint, and running the named command then lets the same
  dispatch run the release: `winter:service-test`.
- The change note is valid: `winter:notes-check`.
