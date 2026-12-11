---
name: lint-command
external: github:paul-gross/winter#725
depends-on:
  - lint-run
  - ignore-staleness
code:
  - winter-workspace/crates/core/src/termination.rs::CommandError
  - winter-workspace/crates/core/src/output.rs::dim
---

# `winter lint` prints each scope's findings as a report or as JSON events, and exits on failures

Adds `crates/core/src/commands/lint.rs` and the `lint` topic, and builds [lint.md](../spec/lint.md), Interfaces:
Command, Writing JSON, Human report, and Exit. The command row, shape C, and the exit codes are the delivered
[command surface](../../../../delivered/parallel-workspaces/component-runtime/spec/command-surface.md),
[output formats](../../../../delivered/parallel-workspaces/component-runtime/spec/output-formats.md), and
[results and exit codes](../../../../delivered/parallel-workspaces/component-runtime/spec/results-and-exit-codes.md).
Delivers the refusal and no-match bullets of `product:quality-content-scope` and its header per scope; the refusal of
`--changed` outside a repository of `product:quality-changed-content`; the `--show-ignored`, report, event, and exit
bullets of `product:quality-exemption-accountability`; and `engineering:quality-read-authority` for the command. The
reference's cumulative reprint is layout under `decision:functional-parity`. Builds on `lint::run` of `lint-run`.

## Change

- `commands/lint.rs` registers `lint [SCOPES]... [--all] [--changed] [--json] [--show-ignored]` and makes one call to
  `lint::run` with the context's ports, host, interrupts, environment, `Diagnostics`, working directory, and request.
  `Selection` and `Scope` errors end as `Termination::Command`, `Config` and `Internal` as their own endings, each exit
  1 with nothing on stdout. `NoMatch` writes `No scope matched: <names joined by " ">` through `output::line`, under
  `--json` too, exit 0. `Completed` ends as `Termination::Reported` when failed, else `Success`; `Stopped` ends as its
  ending.
- With `--json` the sink writes each event through `Results::event` with the keys of Writing JSON: `started`, `finding`,
  `ignored` only with `--show-ignored`, and `finished`.
- Without it the sink writes one block per scope when its `Finished` arrives, as Human report gives it: the header, the
  no-contributor line, the `[<source>]` groups with glyph, check, location, message, and a failure's remediation, the
  `[ignored]` group, and the footer. The footer of a scope with failures goes to stderr through `diagnostics::notice`,
  unstyled; styles are written only when the stream is a terminal.
- `lint.rs` re-exports `scopes::Request` with `pub use`. `CommandError` gains `Lint(#[from] LintScopeError)`.
  `output.rs` gains `green`, `yellow`, `red`, and `cyan` beside `dim` and `bold`.
- `crates/core/topics/lint.md` covers what lint.md, Domain, lists for it, and `root.md` references it.
- `context/architecture/structure.md`'s `lint.rs` row becomes the row of lint.md, Domain, with the `scopes::Request`
  re-export.
- `crates/core/tests/root.rs` `REGISTERED` gains `lint` in its sorted place, its length one more, as its comment asks of
  a newly visible command.
- `context/standards/testing.md`, Tiers, adds to the component tests that call an entry a command does reach the
  component test files of `lint-scopes`, `extractability`, `file-size`, `required-services`, `ignore-rules`,
  `ignore-staleness`, and `lint-run`, now that `winter lint` reaches their entries: each asserts on typed values
  (`Resolution`, `LintFinding`, `IgnoreOutcome`, `LintEvent`) or on fixtures, such as unreadable files and a fake
  program port, that the command cannot set up through its arguments.

## Acceptance

- Component tests (`workspace:component-test`) of `lint alpha --json` in the fixture of `lint-run`: the first line
  parses to an object with `type` `started`, `scope` `env`, `label` `env: alpha`, and `paths` the two absolute worktree
  paths; each `finding` has exactly the keys `type`, `source`, `check`, `status`, `message`, `file`, `line`, and
  `remediation`, with `null` for an absent file, line, or remediation; the last line is `finished` with exactly
  `contributors`, `total`, `fails`, `warns`, and `ignored`; the run ends `Termination::Reported`, exit 1.
- A component test: with a rule matching one finding, `--json` writes no `ignored` line and `finished` has `ignored` 1;
  with `--show-ignored` one `ignored` line carries the finding's keys and `rule`, the rule's label.
- A component test: two scopes whose first has a failing finding write the events of both before the run ends
  `Termination::Reported`; a run whose findings are all `warn` ends `Success`.
- Component tests: `lint a/b`, `lint ""`, `lint api --all`, `lint ghost`, a name both a project and an environment, and
  `lint --changed` outside a repository each end `Termination::Command`, exit 1, with stdout empty and one `error:` line
  naming the cause, with and without `--json`; a configuration that does not parse ends `Termination::Config`.
- A component test: `lint 'zz*' 'yy*' --json` writes `No scope matched: zz* yy*` as its one line and succeeds.
- A component test of the human report: a scope whose one finding is the workspace script's `warn` writes
  `lint scope: env: alpha`, the `[project]` group, and the footer `! 1 warn / 1 finding(s)` on stdout; one whose one
  finding is a `fail` writes the footer `✗ 1 fail / 0 warn / 1 finding(s)` on stderr and not on stdout; an empty
  `--changed` scope writes its header and `no lint checks are contributed by any installed extension` and no footer.
- Unit tests (`workspace:unit-test`) of the human report: the events of lint.md's example give its stdout lines, then
  its stderr footer, line for line; with a terminal, `✓` is green, `!` yellow, `✗` red, and an `[ignored]` rule label
  cyan; without one no escape is written; a scope with no warning or failure and one suppressed finding ends
  `✓ no findings / 1 ignored`.
- A component test: `lint alpha` and `lint alpha/x` each record the command attribute `winter.env` = `alpha`, the second
  though it is refused.
- A component test with the stand-in git of `crates/core/tests/support/stand_in_git.rs`: every git call of a `--changed`
  run is `rev-parse`, `status` with `--no-optional-locks`, `diff --name-only`, or `check-ignore`, and no file of the
  fixture changes and no lock file appears across the runs above.
- A component test: a candidate environment directory that cannot be listed ends the run as `Termination::Internal`,
  exit 1, with stdout empty and one error line on stderr.
- The topic coverage and command-span tests, and the exact-list root help test of `crates/core/tests/root.rs`, pass with
  `lint` among the visible commands, and the architecture tests (`workspace:architecture`) pass with `commands/lint.rs`
  naming none of the command-file names.
- `cargo dev gate slice` exits 0 (`workspace:slice-gate`).

## Out of scope

- Recorded parity scenarios: `lint-scenarios`.
