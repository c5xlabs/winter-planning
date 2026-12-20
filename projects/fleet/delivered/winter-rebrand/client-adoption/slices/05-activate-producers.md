---
name: activate-producers
depends-on:
  - refresh-hooks
  - mixed-role-proof
---

# Activate the switched producers

Run the [live activation](../spec.md#flows) for `product:worker-entry`, then publish the operator-facing
[producers](../spec.md#interfaces) under `decision:winter-rebrand/client-first` and
`decision:winter-rebrand/context-entry`. It waits for a pinned Blizzard build carrying the new producers.

## Change

- Switch operational graphs and their shared prompts, workspace instructions, usage guidance and operator scripts to the
  Winter commands for live operations. Name the host that must run each local-only task.
- Leave the activation itself to the fleet operator, by hand, under `decision:winter-rebrand/manual-activation`.

## Acceptance

- `blizzard-infra:graph-mint` checks the effective operational prompts and local guidance and that every destination
  resolves.
