---
name: activate-producers
depends-on:
  - writer-hold
  - refresh-hooks
  - mixed-role-proof
code:
  - blizzard-infra/deploy/blizzard-hub.toml
  - blizzard-infra/deploy/compose.yaml
---

# Activate the switched producers under the hold

Run the [live activation](../spec.md#flows) for `product:worker-entry`, `product:automation-hold` and
`product:outstanding-assignments`, then publish the operator-facing [producers](../spec.md#interfaces) under
`decision:winter-rebrand/client-first` and `decision:winter-rebrand/context-entry`. It waits for a pinned Blizzard build
carrying the hold and the new producers.

## Change

- Configure `hold.directory` in the managed deployment definitions, with the deployment owner writing `request.json` as
  the hub user.
- Switch operational graphs and their shared prompts, workspace instructions, usage guidance and operator scripts to the
  Winter commands for live operations. Name the host that must run each local-only task.
- Extend the operator procedure to record prior pauses, drain every participating host, deploy under hold, refresh
  installed hooks and recheck issued work before publishing and restoring availability.

## Acceptance

- `blizzard-infra:updater-smoke` exercises the directory across recreation. An unavailable request or stale process
  acknowledgement cannot authorize the switch.
- Extend `blizzard:service-test-scoped` to exercise the activation procedure with active work across projects. A timeout
  postpones deployment without interrupting a worker. On success, require fresh hold acknowledgement, verified effective
  hooks and restored prior pauses before recording adoption.
- `blizzard-infra:graph-mint` checks the effective operational prompts and local guidance and that every destination
  resolves.
- Extend `blizzard-infra:prod-procedures` to record the activation: acknowledgement before refresh, effective hooks on
  each host, a repeated inventory with no live Blizzard command left in an editable producer and a first new assignment
  completing through the Winter commands.
