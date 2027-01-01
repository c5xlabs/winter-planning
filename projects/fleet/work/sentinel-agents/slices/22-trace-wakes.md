---
name: trace-wakes
external: github:c5xlabs/winter-fleet#3200
depends-on:
  - take-a-sentinel
  - spend-limit
code:
  - blizzard/src/winter_fleet/foundation/trace_ids.py::chunk_trace_id
  - blizzard/src/winter_fleet/hub/domain/observability/tracing/sweep.py::TraceExportSweep
---

# Trace each wake from the hub

Tells one trace for each wake that started, with its wait, outcome, and cost. Delivers `engineering:wake-trace` and the
hub's part of `engineering:wake-trace-contract` for `product:sentinel-traces`. Spec [traces.md](../spec/traces.md).
Behind the flag, and only where tracing is on.

## Change

- Publishes the wake's trace and span ids under prefixes of their own.
- The export sweep reads closed wakes with a cursor of its own, `wake_trace_cursor`, and tells `sentinel wake` and
  `sentinel wait`.
- The root links to the step that caused the wake and carries the tokens and cost.
- The spans and attributes join the trace dictionary, with goldens for a finished, a cut-short, and a lost wake.

## Acceptance

- Three wakes of one conversation make three traces that share a conversation id, each with its own cost
  (`blizzard:component-test-scoped`).
- A wake lost with its runner is told once, with error status and that outcome (`blizzard:component-test-scoped`).
- The link names the span id the escalated step was told under (`blizzard:component-test-scoped`).
- No span holds instructions, notes, a report, or a turn (`blizzard:component-test-scoped`).
- The additions pass the trace contract, and the chunk goldens are unchanged (`blizzard:trace-contract`,
  `blizzard:compat`).
