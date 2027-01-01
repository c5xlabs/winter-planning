---
name: trace-model-runs
external: github:c5xlabs/winter-fleet#3200
depends-on:
  - trace-wakes
  - take-up-sentinels
code:
  - blizzard/src/winter_fleet/runner/tracing/receiving.py::TelemetryReceiver
  - blizzard/src/winter_fleet/runner/tracing/receiver.py::admit
  - blizzard/src/winter_fleet/hub/api/trace_continuation.py::TraceGatedFastAPI
---

# Trace the model's runs and commands

Adds the runs of the model and the commands it ran to a wake's trace. Delivers `engineering:wake-trace-context` and the
rest of `engineering:wake-trace-contract` for `product:sentinel-traces`. Spec [traces.md](../spec/traces.md). Behind the
flag, and only where tracing is on.

## Change

- The runner tells each run of the model as it ends, under the wake's trace.
- The tool server asks for the running invocation's context on each call and hands it to the CLI.
- The span receiver accepts a session's secret, and keeps only spans of the wake in hand. The hub continues a
  traceparent from a conversation's credential only for that wake.

## Acceptance

- Two events in one session put each command under its own event's trace (`blizzard:component-test-scoped`).
- A span of a closed wake, of another trace, or with an id the hub or runner tells is dropped
  (`blizzard:component-test-scoped`).
- A worker's spans are received as before (`blizzard:component-test-scoped`).
- Cost and tokens are on the root alone, and the dictionary and goldens agree (`blizzard:trace-contract`).
