---
name: deprecate-python-clients
depends-on:
  - mixed-role-proof
code:
  - blizzard/src/blizzard/cli/main.py::blizzard
  - blizzard/contracts/cli/hub.json
  - blizzard/contracts/cli/runner.json
  - blizzard/tests/fleet-cli/inventory.py
---

# Deprecate the Python clients

Mark the Python live-client commands deprecated for `product:python-client-deprecation` and
`engineering:python-client-freeze` under `decision:winter-rebrand/compatibility`.

## Change

- Classify every `blizzard hub` and `blizzard runner` command, alias and option as live client or local maintenance from
  the fleet CLI inventory. Mark each live-client command deprecated in click, naming its Winter replacement on stderr.
- Record the marks in `contracts/cli/` and write a change note per command with its replacement and the removing
  release.
- Leave local maintenance commands unmarked; their names change under `epic:winter-rebrand/service-runtime`.

## Acceptance

- `blizzard:cli-contract` records a deprecation mark on every classified live-client command and on no local maintenance
  command.
- `blizzard:unit-test-scoped` shows a deprecated command keeps its stdout and exit status and writes the replacement
  only to stderr.
- `blizzard:compat` passes against the supported release with the marks in place.
- `blizzard:change-notes` renders one deprecation row per command with its replacement and removing release.
