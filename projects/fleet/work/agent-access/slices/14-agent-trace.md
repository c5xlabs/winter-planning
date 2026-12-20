---
name: agent-trace
depends-on:
  - agent-principal
  - fleet-session-cli
code:
  - blizzard/src/blizzard/cli/operator_trace.py::OperatorTrace
  - blizzard/src/blizzard/hub/api/trace_continuation.py::TraceGatedFastAPI
  - blizzard/src/blizzard/runner/tracing/receiver.py::route_spans
  - blizzard/projects/fleet-cli-core/src/trace.rs::Trace
---

# Put an agent's commands in its step's trace

Nests an agent-operator's commands, and the hub requests they make, in the trace of its step. Delivers
`engineering:hub-acts-in-step-trace`. Spec [Tracing](../spec.md#tracing).

## Change

- In a fleet session both hub CLIs open a span under `BLIZZARD_TRACEPARENT` and post it to the runner's receiver with
  the lease token.
- The hub accepts a step token as a caller whose trace may be continued, and continues it only when the trace id is that
  of the token's chunk.
- The request's span carries `blizzard.caller` `agent` and `blizzard.chunk.id`.
- A person's commands trace as they do today, and a fleet session is given no trace backend's credential.

## Acceptance

- A `traceparent` for the token's own chunk is continued, and one for another chunk starts a new trace
  (`blizzard:component-test-scoped`).
- A hub command run in a fleet session posts one span to the receiver, under the step's, which admits it with its
  declared attributes, from both CLIs (`blizzard:component-test-scoped`, `fleet-cli:slice`).
- The trace contract lists what was added (`blizzard:trace-contract`).
