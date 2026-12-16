---
name: background-dispatch
external: github:paul-gross/winter#822
depends-on:
  - focus-bindings
  - program-exchange
  - epic:workspace-dashboard/agent-view
code:
  - winter-workspace/crates/core/src/dashboard.rs::Dashboard
  - winter-workspace/crates/core/src/dashboard/work.rs::Work
  - winter-workspace/crates/core/src/dashboard/work.rs::WorkKind
  - winter-workspace/crates/core/src/dashboard.rs::footer
---

# Dispatch background actions and report session outcomes

Connect [Interfaces](../spec.md#interfaces) to [Flows](../spec.md#flows) for `product:selection-actions`,
`engineering:plugin-action-tracing` and `engineering:observability-isolation` under `assume:plugin-action-admission`.

## Change

- Activate background bindings, show effective shortcuts and continuation hints, and validate a captured request off the
  input loop. Reserve session mutation admission through reap and never replay a side effect.
- Carry completion at session scope, post attributed success or failure, and trace the operation under its own root.
  Report terminal actions as unsupported until the terminal adapter is connected.
- Supply the shared one-shot scheduler with separate paths to replace an observer series and continue its next chunk.
  Keep fair admission and cancel superseded work by read key. Observers are activated in
  `epic:workspace-dashboard/contributions`.
- Extend `workspace:manual-dashboard` to verify controlling-terminal isolation before this slice lands.

## Acceptance

- `workspace:unit-test`: scripted terminal and program ports exercise `o`, whole-environment `D` and `yp`. Verify the
  exact scoped request, busy refusal during reconciliation, no dispatch on refresh and one completion after pop.
- `workspace:unit-test`: a stale path, failed child and cancellation produce distinct outcomes. Verify the linked trace
  root and the child launch overlay: the action's `TRACEPARENT` replaces the caller's, and an absent action `TRACESTATE`
  removes the caller's. Private payloads and output appear in neither trace attributes nor diagnostics.
- `workspace:unit-test`: saturate read slots with scripted callers. A deliberate action retains capacity, a continuation
  waits its turn without superseding its series, a newer series replaces only its own pending work, and shutdown joins
  every worker.
- `workspace:manual-dashboard`: run the background action through the dashboard in the scratch exercise. Record the
  stand-in's separate session and lack of a controlling terminal under `engineering:plugin-verification`.
