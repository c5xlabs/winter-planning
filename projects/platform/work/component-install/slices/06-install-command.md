---
name: install-command
depends-on:
  - version-cache-adapter
  - github-release-source
code:
  - winter/crates/platform/src/cli.rs::command
  - winter/crates/platform/src/cli.rs::Request
  - winter/crates/platform/src/cli.rs::Control
  - winter/crates/platform/src/cli.rs::select_route
  - winter/crates/platform/src/cli.rs::control_reply
  - winter/crates/platform/src/capture.rs::capture_failure_reply
  - winter/crates/cli/src/main.rs::Host
  - winter/crates/cli/src/main.rs::main
  - winter/crates/cli/src/main.rs::run
external: github:c5xlabs/winter#69
---

# Wire the install command

Register `winter install` and render its results by [Interfaces](../spec.md#interfaces), and wire the two host adapters
into `main.rs` by the `main.rs` flow of [Flows](../spec.md#flows). It delivers `product:install-component-version` and
`product:install-selected-versions` to the person running `winter`, and the rendered failures of
`product:explain-install-failure`.

## Change

- Register `install` as a clap subcommand listed under the root help's `Commands:`, not in `SURFACE`; `select_route`
  maps it before the generic subcommand arm to `Request::Install`, `Control::InstallHelp`, or a `UsageError`.
  `help_content_is_production_only` stops banning `install`.
- Add `install_reply` in `cli.rs` and `install_capture_failure_reply` in `capture.rs`, both re-exported from `lib.rs`,
  with the outcome lines, diagnostics, and exit codes the Interfaces tables give.
- Add `Host.releases` and `Host.cache` and the install route function in `main.rs`, which captures the working directory
  only for the no-argument form and passes `Limits::DEFAULT` and `CliIdentity.version`.
- Resolve `ReleaseFork::for_request` before constructing the source or consulting the cache. Pass the validated fork to
  `Host.releases` and the matching cache home to `run_install` together. Export the two `cli.rs` replies in
  [Component rehearsal](../spec.md#component-rehearsal) for `product:workspace-rehearsal`. Keep dispatch unchanged.
- In `context/architecture/structure.md`, record `install` as a registered subcommand, install deriving XDG directories,
  and the `InstallError` and install `CaptureError` rows of Errors and replies. Add the test subjects to
  `context/standards/testing.md`.
- Add an `added` change note for `winter install` under `changes/unreleased/`, including the exact-version fork
  override.

## Acceptance

- `install`, `install hub 1.2.3`, `-v install`, and `install --help` route as the Interfaces section says, and an
  unknown role, a malformed version, a role without a version, an extra argument, and a leading `--winter=PATH` are
  usage errors: `winter:unit-test`.
- `install_reply` renders each outcome, each failure cause's diagnostic, and the no-selection diagnostic, exiting `0` or
  `1` as tabled; a capture failure renders `winter: cannot install:` with exit `126`: `winter:unit-test`.
- A parent sync warning leaves `fetched` on stdout and exits `0` with the role, version and error on stderr. A rehearsal
  retains the warning after its source line. In a mixed report another role's failure still exits `1` and both messages
  appear in role order: `winter:unit-test`.
- The root help lists `install`, and `winter install --help` prints the subcommand's own help: `winter:unit-test`.
- The named form captures no working directory and the no-argument form captures it once: `winter:unit-test`.
- A valid override reports the fork and isolated home on stderr without changing the outcome line or exit code. Invalid
  input exits `1`, names only the variable and reaches neither source nor cache: `winter:unit-test`.
- With all three variables set, each explicit version passes only its role's fork and matching cache home to the
  adapters. A missing matching key or a bare `install` uses the ordinary source and cache. An unknown role remains a
  usage error even if a matching environment key exists: `winter:unit-test`.
- In a new `tests/service/install.rs`, the built `winter`, pointed at the fixture source in an isolated tree, sends
  `User-Agent: winter/<its version>`, fetches a named release that `winter <role>` then runs, reports it
  `already-present` on a second run with no request made, and fails an unknown version with exit `1`:
  `winter:service-test`.
- The no-argument form fetches the pin, `.winterrc`, and user-default selections, continues past a failing role with
  exit `1`, and with no selection names the searched files with exit `1`; every selection file is byte-identical
  afterwards: `winter:service-test`.
- The change note is valid: `winter:notes-check`.

## Out of scope

- The `NotCached` hint belongs to `not-cached-hint`; cross-process, signal, TLS, and proxy cases to
  `prove-install-boundaries`.
