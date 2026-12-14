---
name: switch-producers
depends-on:
  - stage-roles
  - instruction-inventory
  - writer-hold
code:
  - blizzard/src/blizzard/runner/runtime.py::Runtime
  - blizzard/src/blizzard/runner/harness/harness_shared.py::build_identity_env
  - blizzard/src/blizzard/runner/harness/worker_hooks.py::HEARTBEAT_HOOK_COMMAND
  - blizzard/src/blizzard/runner/harness/worker_hooks.py::SESSION_END_HOOK_COMMAND
---

# Switch commands issued to new workers

Apply the [producer map](../spec.md#interfaces) and [dispositions](../spec.md#data) for `product:worker-entry`,
`product:outstanding-assignments`, `engineering:role-selection` and `engineering:instruction-inventory` under
`decision:winter-rebrand/context-entry`.

## Change

- Switch ask defaults, heartbeat and session-end hooks, preambles and packaged graphs. Distinguish local tools and
  inspect explicit overrides.
- Stage the launcher and selected runner in the journey and crash harnesses and their CI jobs alongside the default
  change. Handle dispatch failures in the generated notification hooks themselves.
- Document binding changes and reversal without withdrawing either required client.

## Acceptance

- `blizzard:component-test-scoped` exercises fresh and resumed harnesses with the lease and trace parent, no operator
  session and no Python client on the worker path. Invoke actual hooks with a missing launcher, unset selection or
  absent binary: each warns without secrets, exits successfully and reports no receipt. Ordinary asks fail.
- `blizzard:journey` and the answer-wake case in `blizzard:crash-sweep-ci` run the mock worker's default
  `winter runner ask`, observe the leased question at the hub and resume with the answer.
- `blizzard:service-test-scoped` checks effective packaged prompts, local guidance and new assignments. Repeating a
  disposition preserves prior evidence and creates no second lease.
- `blizzard:service-test-scoped` defers an unsafe same-name mint. Reverse from a previously unselected role with queued
  and resumed Winter assignments; both still run their commands and hooks before selection cleanup.

## Out of scope

- Operational graphs, workspace instructions, usage guidance and operator scripts, which reach callers as soon as they
  merge: `activate-producers`.
