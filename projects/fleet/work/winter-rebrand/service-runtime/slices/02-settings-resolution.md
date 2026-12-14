---
name: settings-resolution
depends-on:
  - epic:winter-rebrand/python-package
code:
  - blizzard/src/blizzard/hub/config.py::HubConfig
  - blizzard/projects/hub-cli/src/sessions.rs::Sessions
  - blizzard/src/blizzard/runner/harness/harness_shared.py::build_identity_env
---

# Resolve public settings across producers and readers

Use the [settings map](../spec.md#interfaces) and [resolution rules](../spec.md#flows) for `product:runtime-settings`
and `engineering:runtime-contracts` under `decision:winter-rebrand/runtime-names`.

## Change

- Implement paired readers and writers for approved file and environment names. Keep established precedence, bootstrap
  rules, credential sources and session keys.
- Inject both spellings of the worker identity and have both Rust clients read both. Send `X-Winter-*` headers and have
  the hub and runner accept both header spellings.
- Refuse conflicts before side effects. Preserve permissions and one writable configuration per root.
- Update host harness and mock fixture readers alongside fresh writers so neither misses the configured database.
- Update container filename detection, image defaults and health port resolution before enabling new writers.

## Acceptance

- `blizzard:config-contract` and `blizzard:component-test-scoped` cover missing, single, matching, malformed and
  conflicting sources. Errors identify the source without disclosing values or writing state.
- `fleet-cli:full` and `blizzard:trace-contract` verify the same login, host and worker scope, trace continuity and no
  fallback on a denied lease.
- `blizzard:service-test-scoped` and `blizzard-mock:unit-test-scoped` read freshly initialized roots and legacy
  fixtures. A mock fixture naming a database outside its root is refused under either spelling.
- `blizzard:image-smoke` sets only replacement names for a custom root and port. The probe reaches the actual listener
  and restart reuses the file without a second init. Repeat with supported old inputs.
