---
name: redact-keys
external: github:c5xlabs/winter-fleet#3136
depends-on:
  - key-record
code:
  - blizzard/src/winter_fleet/foundation/platform_tracing/redaction.py::RedactingExporter
  - blizzard/src/winter_fleet/foundation/logging.py::LogFormat.apply
---

# Keys redacted from spans and logs

Replaces anything that matches the key's documented pattern before a span or a log line leaves the process
([Data](../spec.md#data)). Delivers the log and trace half of `engineering:key-hashed-at-rest`, before any key can be
issued.

## Change

- `RedactingExporter` replaces matching text wherever a span can hold it: name, attributes, events, and status.
- A log processor does the same in every output format, rendered tracebacks included.
- Both read one pattern, kept beside `KeyToken`'s form in `foundation/`. Query-string removal stays as it is.

## Acceptance

- A key planted in a span's name, an attribute, an event, and a status message reaches the exporter in none of them, and
  text that only resembles one is untouched (`blizzard:unit-test-scoped`).
- A key planted in a bound field, a message, and an exception is absent from the JSON and the console output
  (`blizzard:unit-test-scoped`).
- The import boundaries hold (`blizzard:import-boundaries`).

## Out of scope

- Step and connection tokens, which `epic:agent-access` and `epic:mcp-server` add to the pattern.
