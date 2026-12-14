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
  - blizzard/src/blizzard/runner/tracing/receiver.py::PROGRAM_SERVICE_NAME
  - blizzard/src/blizzard/runner/harness/claude_code/telemetry_plan.py::CLAUDE_CODE_SERVICE_NAME
  - blizzard/src/blizzard/foundation/cli_spans.py::SCOPE_NAME
  - blizzard/projects/fleet-cli-core/src/trace.rs::Trace::finish
---

# Rename trace names in one schema raise

Apply the trace names of the [interfaces](../spec.md#interfaces) for `product:trace-names` and
`engineering:trace-schema` under `decision:winter-rebrand/trace-break`. This is the epic's one breaking change: it
breaks saved trace queries, boards and triggers, and lands under the change policy in `docs/versioning.md`.

## Change

- Rename every `blizzard.*` span attribute, resource attribute and instrumentation scope name to `winter.fleet.*`, and
  the service names to `winter-hub`, `winter-runner`, `winter-chunk`, `winter-worker-program`, `winter-claude-code` and
  `winter-fleet-cli`, in the Python services and the Rust clients together. No span records both spellings.
- Keep the `blizzard-*/v*/` seeds of `foundation/trace_ids.py`, so trace and span ids do not change.
- Raise the trace schema version, now `winter.fleet.trace.schema_version`, and the instrumentation scope version
  together. Regenerate `contracts/traces/dictionary.json` and the golden spans, and add one `trace` allowance per
  supported line to `contracts/compat/allowances.toml`.
- Let the runner's span receiver and its reserved service names accept spans from a client of the previous release
  within the skew window, forwarding them as received.
- Add the upgrade note to `docs/deployment/tracing.md` and the breaking change note, mapping each old name to its
  replacement and stating that services `winter-hub` and `winter-runner` are the daemons, while client spans carry
  `winter-fleet-cli`.

## Acceptance

- `blizzard:trace-contract` matches the regenerated dictionary and golden spans, reproduces the unchanged id vectors,
  and no assembled span carries a `blizzard.` attribute or a `blizzard-` service name.
- `fleet-cli:full` shows each Rust client exporting `winter-fleet-cli` spans with `winter.fleet.*` attributes.
- `blizzard:service-test-scoped` shows the runner receiver accepting a previous-release client span and forwarding it
  unchanged.
- `blizzard:compat` passes with no allowance outside the `trace` surface, and `blizzard:change-notes` finds the breaking
  note with its upgrade section.
- `blizzard:egress-contract` passes unchanged, since no egress column carries a trace name, and
  `blizzard:docs-references` passes with the upgrade note.
