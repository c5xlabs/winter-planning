---
name: conformance-check
external: github:c5xlabs/winter#137
depends-on:
  - launcher-help
code:
  - winter/crates/platform/src/cli.rs::usage_error
  - winter/crates/platform/src/cli.rs::usage_reply
---

# Check a CLI against the style

Repository: `c5xlabs/winter`. Nothing tells a contributor that a new command departs from the style. Add
[the check](../spec.md#the-check) under `decision:cli-style/shared-check`, and bring the launcher to a clean pass, which
proves the check on a real CLI. The launcher prints clap's own errors today, in another form than Workspace's, and
`winter wrkspace` gets no suggestion because clap doesn't know the tools' names. Delivers the launcher's part of
`product:recover-from-a-mistake`, `product:use-the-command`, and `product:guides-out-of-the-way`.

## Change

- Add `scripts/cli-conformance.py`, with fixtures that break each assertion, and run it on the built launcher in
  `cargo dev check`. It doesn't descend into the three tools, which are other executables.
- The launcher's usage errors take the form in [One error](../spec.md#one-error), and suggestions cover the tools as
  well as its own commands.
- Add `context topics` and the `variables` and `exit-codes` guides.
- `run`, `use`, and `install` show an example each.

## Acceptance

- Each assertion fails on the fixture that breaks it and names the command and the assertion (`winter:check`).
- The launcher passes with nothing skipped, and the run opens no network connection (`winter:check`).
- `winter wrkspace` suggests `workspace` and exits 2. A Python command that is not turned on still gets its own refusal
  (`winter:unit-test`, `winter:service-test`).
- The verification matrix lists the check, and the change carries a note (`winter:notes-owed`).
