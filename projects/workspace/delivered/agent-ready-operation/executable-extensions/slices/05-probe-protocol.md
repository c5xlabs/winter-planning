---
name: probe-protocol
external: github:paul-gross/winter#608
---

# Read a doctor probe's output into results

Adds `crates/core/src/checks.rs` with `CheckStatus` and `ProbeResult` of
[invocation-contract.md](../spec/invocation-contract.md), Check results, and the parser of its Probe protocol section.
The parser turns a probe's captured stdout, stderr, and exit into results in stdout order. Delivers the "invalid
response" acceptance of `engineering:invocation-authority` and the probe half of the check-outcome bullet of
`product:controlled-execution`: every outcome, an invalid response included, is one result that says which it was. The
result travels as serialized text and not as host objects, under `engineering:external-participation`. The unknown array
or object status is a registered deviation under `decision:reference-crashes`. Nothing calls the parser yet.

## Change

- `checks.rs` holds `CheckStatus { Pass, Warn, Fail }`, `ProbeResult` with the spec's fields, and a parser of one
  probe's output that takes the source label, stdout, stderr, and exit.
- Lines are split as Python's `str.splitlines` splits them, each line stripped of surrounding white space, and blank
  lines skipped. Each line is parsed as Python's `json.loads` parses one line, so it accepts `NaN`, `Infinity`, and
  `-Infinity`, and a repeated key keeps its last value.
- Each row of the protocol's Input table maps as the table gives. A line that is not JSON, JSON that is not an object,
  and an object without a non-empty string `name` each give `warn` named `doctor`. An unknown `status` gives `warn`
  under the given name, naming the status. That includes an array or object. `message` absent or null is `""`, and any
  other value is Python's `str()` of it. A falsy `remediation` is none, and any other value is Python's `str()` of it.
- A non-zero exit appends one `fail` named `doctor`. Its message is the stripped stderr, or names the exit code when
  stderr is empty.
- `lib.rs` declares the module, and `context/architecture/structure.md` gains its row.

## Acceptance

- Unit tests, one per row of the Input table: a line `not json` gives `warn` named `doctor` whose message holds the
  start of the line. `[1]` and `"x"` each give `warn` named `doctor`. `{"status":"pass"}` and `{"name":""}` each give
  `warn` named `doctor`. `{"name":"db","status":"meh"}` gives `warn` named `db` whose message names `meh`.
  `{"name":"db","status":[1]}` gives `warn` named `db`.
- Unit tests of the field rules: `"message": 5` gives `"5"`, `true` gives `"True"`, `[1, "a"]` gives `"[1, 'a']"`, `1.0`
  gives `"1.0"`, and null or absent gives `""`. `"remediation"` of `""`, `0`, `false`, `[]`, or null gives none, and `2`
  gives `"2"`.
- Unit tests of the lines: `\r\n`, `\r`, `\x0b`, `\x0c`, `\x1c`, `\x85`, and `U+2028` each split a line. A line of white
  space is skipped. Leading and trailing white space does not prevent a parse. `{"name":"a","status":"pass","x":NaN}` is
  read.
- A unit test of order: three lines and exit 2 with stderr `" boom\n"` give the three results in line order, then a
  `fail` named `doctor` whose message is `boom`. With empty stderr, that message names the code 2.
- A unit test: an exit of 0 with no output gives no result.
- `cargo dev gate slice` exits 0.

## Out of scope

- Starting a probe and the results the binary composes itself: `probe-runners`.
- The finding protocol: `finding-protocol`.
- Printing results and the exit code of `winter doctor`: `epic:agent-ready-operation/workspace-diagnostics`.
