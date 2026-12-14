---
name: refresh-hooks
depends-on:
  - switch-producers
code:
  - blizzard/src/blizzard/runner/harness/claude_code/worker_settings.py::WorkerSettings
---

# Refresh generated hooks on an existing host

Build the reversible [hook refresh](../spec.md#interfaces) for the existing-host acceptance of `product:worker-entry`
and the effective-hook check of `engineering:role-selection`.

## Change

- Record each installed binding's effective settings path, ownership, mode, digest and previous bundle selection. On the
  stopped host, back up runner-owned files and re-render them with the binding's `scaffold_runtime` renderers from the
  new wheel, then recompose bundled settings through host startup.
- Stop on drift or collision and restore saved files and prior selections as a set. Never run whole-host `init`, edit
  immutable snapshots or overwrite custom settings.
- Rehearse the refresh on an existing isolated host and document it for operators.

## Acceptance

- `blizzard:service-test-scoped` upgrades legacy generated files with and without a bundle, observes hook receipt after
  staging is removed, refuses custom-file collisions and restores prior files and permissions without reinitializing the
  host.
