---
name: local-commands
depends-on:
  - epic:winter-rebrand/python-package
code:
  - blizzard/src/blizzard/cli/entry.py::hub
  - blizzard/src/blizzard/cli/entry.py::runner
  - blizzard/src/blizzard/runner/harness/opencode_v2/declaration.py::driver_command
  - blizzard/src/blizzard/cli/dev.py::check_invariants_cmd
---

# Bind service and maintenance commands

After `decision:winter-rebrand/service-names`, implement the [operation inventory](../spec.md#system) for
`product:service-commands` and `engineering:local-ownership`.

## Change

- Map all Python leaves, aliases and stopped-host modes to an owner. Add service entry points and read-only hub
  configuration validation. Keep store locks and document operations that still require hub access.
- Resolve the installed sibling for local driver calls. Preserve existing script bindings to the same implementation.
- Extend the inventory beyond the two role trees to hidden developer commands and deployment subprocesses. Retain
  offline and live invariant checks and map updater probes and downgrades to the invoked image's release.

## Acceptance

- `blizzard:cli-contract` and `fleet-cli:full` account for each operation and mode. Neither a bare client nor a
  connection failure launches a daemon; `winter runner start` still releases only a local pause.
- `blizzard:component-test-scoped` checks local operations without legacy commands, including validation without writes
  or a listener, locked stores, missing drivers and recovery while stopped. Exercise stopped `prompt install`, refusal
  on a failed live call and token verification by `host --check` with an unreachable hub.
- `blizzard:component-test-scoped` exercises both invariant modes and rejects mixed targets. Extend
  `blizzard-infra:updater-smoke` to check prior and candidate image commands and refusal of unknown images.
