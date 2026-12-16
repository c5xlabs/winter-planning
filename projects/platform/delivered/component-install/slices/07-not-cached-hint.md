---
name: not-cached-hint
depends-on:
  - install-command
code:
  - winter/crates/platform/src/cli.rs::dispatch_failure_reply
  - winter/crates/cli/src/main.rs::modern
external: github:c5xlabs/winter#70
---

# Name the install command when a release is not cached

Extend the dispatch `NotCached` reply with the second line [Interfaces](../spec.md#interfaces) gives, delivering the
hint of `product:explain-install-failure`. It lands after `install-command`, so it never names a command that does not
exist.

## Change

- `dispatch_failure_reply` follows the existing `NotCached` line with the hint line of the Interfaces section, naming
  the selection's role and version; the exit code stays `127`.
- Pass the existing `&env.inherited` snapshot from `modern` to the renderer and update its test callers. When
  `repo_variable(selection.role)` is present, prefix the suggested command with `env -u <key>` so it targets the cache
  dispatch searched. Never parse or echo the value or change the launch environment.
- Add a `changed` change note under `changes/unreleased/`.

## Acceptance

- For each role, `NotCached` gives exactly two lines and exit `127`. A matching key, including an empty or invalid
  value, adds the prefix. An unrelated key leaves the ordinary command intact: `winter:unit-test`.
- The built `winter` dispatching an uncached selection prints the hint, and running the named command then lets the same
  dispatch run the release: `winter:service-test`.
- With a valid or malformed matching override exported, run the printed command in the same environment. Only official
  fixture paths are requested, the rehearsal cache is untouched and retrying dispatch runs the official stand-in:
  `winter:service-test`.
- The change note is valid: `winter:notes-check`.
