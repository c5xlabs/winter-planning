---
name: service-command
depends-on:
  - namespace-move
code:
  - blizzard/src/winter_fleet/cli/entry.py::blizzard
  - blizzard/src/winter_fleet/cli/main.py::blizzard
  - blizzard/src/winter_fleet/runner/cli/__init__.py::STOPPED_HOST_COMMANDS
  - blizzard/src/winter_fleet/runner/harness/opencode_v2/declaration.py::driver_command
---

# Run the services with `winter-fleet`

Deliver `product:service-command` through the [entry point map](../spec.md#interfaces) under
`decision:winter-rebrand/service-names`.

## Change

- Add `winter-fleet`, carrying the local commands and the ones that keep a stopped-host mode. A live-only command names
  its Rust replacement instead of running.
- Deprecate `blizzard`, `blizzard-hub` and `blizzard-runner` with one stderr notice and a change note.
- Use `winter-fleet` in every process the services start, the image, the service units, the deployment scripts, messages
  and documentation.
- Tell an upgrading operator to remove the old distribution first, since the two share the old command names.

## Acceptance

- `blizzard:cli-contract` keeps every command the old names had and lists the `winter-fleet` ones.
- `blizzard:component-test-scoped` runs a local command under both names with the same stdout and exit status, with the
  notice on stderr under the old name only, and refuses a live-only command under `winter-fleet`.
- `blizzard:image-smoke` and `blizzard:wheel-smoke` start both services through `winter-fleet` with no notice.
- `blizzard:docs-references` finds no operator guidance — `docs/`, help text or a change note — that tells an operator
  to run an old name.

## Out of scope

- Settings, configuration file names and trace names belong to `epic:winter-rebrand/service-runtime`.
