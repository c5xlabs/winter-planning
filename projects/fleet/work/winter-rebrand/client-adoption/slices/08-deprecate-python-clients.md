---
name: deprecate-python-clients
depends-on:
  - activate-producers
code:
  - blizzard/src/blizzard/hub/cli/command.py::FleetCommand
  - blizzard/src/blizzard/runner/cli/command_base.py::SelectedCommand
  - blizzard/contracts/cli/hub.json
  - blizzard/contracts/cli/runner.json
  - blizzard/tests/fleet-cli/hub.json
  - blizzard/tests/fleet-cli/runner.json
  - blizzard/tests/fleet-cli/inventory.py::reconcile
  - blizzard/tests/fleet-cli/inventory.py::check_leaf
  - blizzard/tests/fleet-cli/compare.py::check
  - blizzard/tests/fleet-cli/refusals.py::run
---

# Deprecate and freeze the Python clients

Mark the Python live-client commands deprecated and freeze them in the [ledger](../spec.md#interfaces) for
`product:python-client-deprecation` and `engineering:python-client-freeze` under
`decision:winter-rebrand/compatibility`.

## Change

- Set click's deprecation flag, naming the `winter <role>` replacement, on every `implemented` leaf in the
  `tests/fleet-cli/<role>.json` ledgers; alias spellings share it. Leave `excluded` local maintenance commands unmarked;
  their names change under `epic:winter-rebrand/service-runtime`.
- Record the marks in `contracts/cli/` and write the `frozen` digest of each implemented contract node to its ledger
  row. Add the `rust-only` state and `rust_options` to the ledger and the spec's reconcile assertions to `reconcile()`
  and `check_leaf`.
- Strip exactly the deprecation notice line from Python reference stderr in `compare.py` and `refusals.py`.
- Add one `deprecated` change note per role with a row per implemented key and alias spelling, its replacement and the
  removing minor.

## Acceptance

- `blizzard:cli-contract` records a deprecation mark on every implemented command and on no excluded one.
- `fleet-cli:slice` keeps the Python parity cases passing with the notice present. `reconcile()` fails on an edit to a
  frozen command's contract, on an unmarked implemented or a marked excluded command and on a new Python registration,
  and passes with a `rust-only` row and a Rust-only option.
- `blizzard:unit-test-scoped` shows a deprecated command keeps its stdout and exit status and writes the replacement
  only to stderr, ahead of any existing warning.
- `blizzard:compat` passes against the supported release with the marks in place.
- `blizzard:change-notes` accepts both notes, each pairing every command and alias with its replacement and removing
  release.
