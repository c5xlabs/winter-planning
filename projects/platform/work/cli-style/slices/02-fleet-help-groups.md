---
name: fleet-help-groups
external: github:c5xlabs/winter-fleet#3025
code:
  - winter-fleet/projects/fleet-cli-core/src/grammar.rs::dispatch
  - winter-fleet/projects/fleet-cli-core/src/grammar.rs::load
  - winter-fleet/tests/fleet-cli/inventory.py::reconcile
  - winter-fleet/tests/fleet-cli/inventory.py::check_no_daemon
  - winter-fleet/scripts/fleet_smoke.py::_probe
---

# Group and describe the hub and runner commands

Repository: `c5xlabs/winter-fleet`. `winter hub --help`, `winter runner --help`, and every group under them print
command names in alphabetical order with no description. Give the [command table](../spec.md#fleets-command-table) group
and summary data and print the proposed [screens](../spec.md#screens). Delivers Fleet's part of
`product:find-the-command`, under `decision:cli-style/help-outside-parity`.

## Change

- Both roots, `hub chunk`, and the nested groups print the text the spec gives.
- Every other group prints its summary, its usage, and its commands with a summary each. The spec doesn't list the
  summaries of single commands outside `hub chunk`; write them from each command's present help under
  `wctx:cli-summaries`, with `hub chunk` as the pattern.
- `-h` works wherever `--help` does, `-V` prints the version at the root, and `help <command>` prints that command's
  help.
- The release scripts and tests that expect help to start with `Usage:` look for the usage line instead.
- A single command's help, every error, and the Python clients stay as they are.

## Acceptance

- The two roots and `hub chunk` match the proposed screens byte for byte (`fleet-cli:bootstrap`).
- A command without a summary or a place in its group fails the build's tests, and so does a listing line over 80
  columns (`fleet-cli:bootstrap`).
- The names listed at every level are still exactly those the Python clients register, plus `help` and `context`
  (`fleet-cli:slice`).
- `chunk -h`, `chunk --help`, and `help chunk` print the same bytes with no service running (`fleet-cli:slice`).
- The packaged clients pass their smoke and install checks (`fleet-cli:full`, `fleet-cli:release-evidence`).
- The change carries a note for both roles (`blizzard:change-notes`).

## Out of scope

- The help of single commands and the form of errors, in `fleet-command-help`.
