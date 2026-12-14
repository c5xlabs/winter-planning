---
name: trace-names
depends-on:
  - local-commands
code:
  - blizzard/src/blizzard/foundation/trace_attributes.py::TRACE_SCHEMA_VERSION
  - blizzard/src/blizzard/hub/domain/observability/tracing/attributes.py::DEFAULT_SERVICE_NAME
  - blizzard/src/blizzard/runner/tracing/attributes.py::DEFAULT_SERVICE_NAME
  - blizzard/src/blizzard/runner/tracing/config.py::RESERVED_SERVICE_NAMES
  - blizzard/src/blizzard/runner/tracing/receiver.py::CLI_SERVICE_NAME
  - blizzard/src/blizzard/foundation/cli_spans.py::SCOPE_NAME
  - blizzard/projects/fleet-cli-core/src/trace.rs
  - blizzard/contracts/traces/dictionary.json
---

# Rename trace names in one schema raise

Apply the trace names in the [settings map](../spec.md#interfaces) for `product:runtime-settings` and
`engineering:runtime-contracts` under `decision:winter-rebrand/trace-break`.

## Change

- Rename every `blizzard.*` span attribute, resource attribute and instrumentation scope name to `winter.fleet.*`, and
  the service names to `winter-hub`, `winter-runner`, `winter-chunk` and `winter-fleet-cli`, in the Python services and
  the Rust clients together. No span records both spellings.
- Raise the trace schema version, now `winter.fleet.trace.schema_version`, and the instrumentation scope version
  together. Regenerate `contracts/traces/dictionary.json` and the golden spans.
- Let the runner's span receiver, its reserved service names and the hub's egress accept spans from a client of the
  previous release within the skew window, storing and forwarding them as received.
- Add the schema upgrade note to `docs/deployment/tracing.md`, mapping each old name to its replacement.

## Acceptance

- `blizzard:trace-contract` matches the regenerated dictionary and golden spans, and no assembled span carries a
  `blizzard.` attribute or a `blizzard-` service name.
- `fleet-cli:full` shows each Rust client exporting `winter-fleet-cli` spans with `winter.fleet.*` attributes.
- `blizzard:service-test-scoped` shows the runner receiver accepting a previous-release client span and the hub egress
  exporting it unchanged.
- `blizzard:egress-contract` and `blizzard:docs-references` pass with the renamed columns and the upgrade note.
