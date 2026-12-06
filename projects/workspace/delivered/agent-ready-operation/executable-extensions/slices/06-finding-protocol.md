---
name: finding-protocol
external: github:paul-gross/winter#609
depends-on:
  - probe-protocol
---

# Read a lint check's output into findings

Adds `LintFinding` of [invocation-contract.md](../spec/invocation-contract.md), Check results, and the parser of its
Finding protocol section to `crates/core/src/checks.rs`. The parser reuses the line, object, message, remediation, and
order rules of `probe-protocol` and adds the `check`, `file`, and `line` fields. Delivers the lint half of the
check-outcome bullet of `product:controlled-execution` and the "invalid response" acceptance of
`engineering:invocation-authority` for findings. The digit string `"²"` is a registered deviation under
`decision:reference-crashes`, and a line outside `i64` reads as none under `decision:functional-parity`. Nothing calls
the parser yet.

## Change

- `checks.rs` gains `LintFinding` with the spec's fields and a parser of one lint check's output that takes the source
  label, stdout, stderr, and exit.
- `check` is `check` when truthy, else `name`, and must then be a non-empty string. A protocol violation gives `warn`
  with check `lint`, under the probe protocol's four cases, and an unknown status keeps the given check.
- `file` is a non-empty string, else none. `line` is an integer that is not a boolean, or a string whose trimmed form is
  all Unicode decimal digits (`Nd`), read as Python's `int()` reads it. Anything else is none, as is an integer outside
  `i64`. A string of other digit characters such as `"²"` is none.
- A non-zero exit appends one `fail` with check `lint`. Its message is the stripped stderr, or names the exit code when
  stderr is empty.

## Acceptance

- Unit tests of `check`: `{"check":"a","status":"pass"}` gives `a`. `{"name":"b","status":"pass"}` gives `b`.
  `{"check":"","name":"b","status":"pass"}` gives `b`. `{"check":0,"name":"b","status":"pass"}` gives `b`.
  `{"check":5,"status":"pass"}` gives `warn` with check `lint`. An object with neither key gives `warn` with check
  `lint`.
- Unit tests of `line`: `7` gives 7. `" 12 "` gives 12. `"٣"` gives 3. `true`, `1.5`, `"1a"`, `"²"`, `""`, and
  `9223372036854775808` each give none. `-3` gives -3.
- Unit tests of `file`: `"src/a.rs"` is kept. `""`, `3`, and null give none.
- A unit test: `not json`, `[1]`, and `{"check":"x","status":"meh"}` give `warn` with checks `lint`, `lint`, and `x`, in
  that order, followed by a `fail` with check `lint` for exit 1 with stderr `oops`.
- A unit test: the message and remediation rules of `probe-protocol` hold for findings, using one case of each.
- `cargo dev gate slice` exits 0.

## Out of scope

- `LintCheckOutcome`, `LintScope`, and running lint scripts: `lint-runners`.
- Suppression through `[lint.ignore]`, and printing findings: `epic:agent-ready-operation/context-quality`.
