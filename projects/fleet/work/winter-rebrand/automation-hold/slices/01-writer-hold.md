---
name: writer-hold
code:
  - blizzard/src/blizzard/hub/config_keys.py::HUB_REGISTRY
  - blizzard/src/blizzard/hub/app.py::lifespan
  - blizzard/src/blizzard/hub/app.py::Sweep
  - blizzard/src/blizzard/hub/delivery/flow_driver.py::FlowDriver
  - blizzard-infra/deploy/blizzard-hub.toml
  - blizzard-infra/deploy/compose.yaml
---

# Hold scheduled and delivery work across restarts

Implement the [local hold](../spec.md#domain) for `product:automation-hold` and `engineering:writer-hold` on the
existing Blizzard line under `engineering:additive-transition`.

## Change

- Declare the boot-time `hold.directory` key. With it set, read the deployment-owned `request.json` and write the
  process-specific `status.json` acknowledgement. Gate boot reconciliation, sweep admission and driver turns, drain
  already admitted work and preserve the original automation modes.
- Persist the accepted generation, drain state and outstanding effects before dispatch. Require reconciliation of
  interrupted drains and uncertain writes before acknowledging or releasing a hold.
- Configure `hold.directory` in the managed deployment definitions once a hub build carrying the hold is pinned, with
  the deployment owner writing `request.json` as the hub user.
- Document external job suspension, allowed calls, uncertain outcomes and explicit release. Leave the key unset and
  unconfigured behavior intact.

## Acceptance

- Extend `blizzard:service-test-scoped` with a due cadence, manual step, active turn and pending delivery. Check drain,
  restart under hold, binding edits, deferred recovery and repeated release without duplicate effects.
- `blizzard:service-test-scoped` drops the response to a committed forge write and kills the draining hub. After
  restart, zero active tasks cannot clear the hold. Resolve against the forge and verify release makes no second write.
- `blizzard:service-test-scoped` refuses a missing, corrupt or regressed request and a stale process acknowledgement
  with the key set, and starts normally without it.
- `blizzard-infra:updater-smoke` exercises the directory across recreation. An unavailable request or stale process
  acknowledgement cannot authorize a switch.
