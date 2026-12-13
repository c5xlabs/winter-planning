---
name: writer-hold
code:
  - blizzard/src/blizzard/hub/app.py::lifespan
  - blizzard/src/blizzard/hub/delivery/flow_driver.py::FlowDriver
---

# Hold scheduled and delivery work across restarts

Implement the [local hold](../spec.md#domain) for `product:automation-hold` and `engineering:writer-hold` on the
existing Blizzard line under `engineering:additive-transition`.

## Change

- Add the protected deployment request and process-specific acknowledgement. Gate boot reconciliation, sweep admission
  and driver turns, drain already admitted work and preserve the original automation modes.
- Persist the accepted generation, drain state and outstanding effects before dispatch. Require reconciliation of
  interrupted drains and uncertain writes before acknowledging or releasing a hold.
- Document external job suspension, allowed calls, uncertain outcomes and explicit release. Include the control
  directory in managed deployment definitions; keep unconfigured behavior intact.

## Acceptance

- Extend `blizzard:service-test-scoped` with a due cadence, manual step, active turn and pending delivery. Check drain,
  restart under hold, binding edits, deferred recovery and repeated release without duplicate effects.
- `blizzard:service-test-scoped` drops the response to a committed forge write and kills the draining hub. After
  restart, zero active tasks cannot clear the hold. Resolve against the forge and verify release makes no second write.
- Extend `blizzard-infra:updater-smoke` to exercise the directory across recreation. An unavailable request or stale
  process acknowledgement cannot authorize the switch.
