---
name: worker-identity
depends-on:
  - epic:winter-rebrand/python-package
code:
  - blizzard/src/winter_fleet/runner/harness/harness_shared.py::build_identity_env
  - blizzard/src/winter_fleet/runner/harness/wiring.py::REFUSED_PREFIXES
  - blizzard/src/winter_fleet/runner/lifecycle/takeover.py::bounded_takeover_env
  - blizzard/src/winter_fleet/runner/process/child_env.py::ChildEnv.for_check
  - blizzard/projects/fleet-cli-core/src/trace.rs::Trace::finish
---

# Carry worker identity under both spellings

Use the worker row of the [settings map](../spec.md#interfaces) for `product:runtime-settings` and
`engineering:runtime-contracts` under `decision:winter-rebrand/runtime-names` and `engineering:identity-boundary`.

## Change

- Inject both spellings of each enumerated worker identity variable, including `WR_WORKER_URL`, `WR_ENV_WORKDIRS` and
  `WR_TRACEPARENT`, and have both Rust clients read both.
- Match worker-env refusal, the check-env identity filter and takeover's env egress against the enumerated names in both
  spellings, never the `WR_` prefix.
- Send `X-Winter-Lease-Token` and `X-Winter-Tenant`; the hub and runner accept both spellings of each. A lease refusal
  still ends the call.

## Acceptance

- `blizzard:component-test-scoped` shows both spellings injected with one trace parent, each filter refusing both
  spellings of an identity name, and none matching a runner setting by its `WR_` prefix alone. With `WR_HOST_TOKEN`,
  `WR_HUB_TOKEN_<NAME>` and `WR_SESSION_SECRET` in the runner's environment, no worker, check or takeover environment
  carries them.
- `fleet-cli:full` verifies the same host and worker scope under either spelling and no fallback to operator credentials
  on a denied lease.
- `blizzard:service-test-scoped` shows the hub and runner accepting each header spelling.
