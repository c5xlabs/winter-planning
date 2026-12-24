---
name: tool-call-spans
depends-on:
  - mcp-endpoint
code:
  - blizzard/src/winter_fleet/foundation/platform_tracing/internal/sampling.py::sampler
  - blizzard/src/winter_fleet/hub/api/trace_continuation.py::TraceGatedFastAPI
---

# A span for each tool call

Traces each call as spec [Tracing](../spec.md#tracing) sets out. Delivers `engineering:tool-call-spans`.

## Change

- Each tool call is a root span of its own, linked to its request's span, with the tool, the connection, the outcome,
  and the caller attributes of `epic:access-model`.
- Trace context an assistant sends is dropped, from its headers and from the message.
- The root sampler always keeps a tool call and passes every other span to the sampler configured today, also when
  `OTEL_TRACES_SAMPLER` names one.
- The trace dictionary and `docs/deployment/tracing.md` gain the attributes.

## Acceptance

- At a ratio of zero, and with `OTEL_TRACES_SAMPLER` set to `always_off`, tool calls are kept and other roots are not
  (`blizzard:unit-test-scoped`).
- A call that carries a `traceparent` in its headers and in its message starts its own trace, linked to its request
  (`blizzard:component-test-scoped`).
- A refused call and a failed one carry their outcome. No span of the call carries an argument, a result, or an error's
  message (`blizzard:component-test-scoped`).
- The additions keep the schema version (`blizzard:trace-contract`, `blizzard:compat`).
