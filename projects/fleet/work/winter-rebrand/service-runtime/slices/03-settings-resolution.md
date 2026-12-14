---
name: settings-resolution
depends-on:
  - epic:winter-rebrand/python-package
code:
  - blizzard/src/blizzard/hub/config.py::HubConfig
  - blizzard/src/blizzard/hub/api/door.py::DOOR_HEADER
  - blizzard/projects/hub-cli/src/sessions.rs::Sessions
---

# Resolve host and operator settings across producers and readers

Use every row but the worker row of the [settings map](../spec.md#interfaces) and the
[resolution rules](../spec.md#flows) for `product:runtime-settings` and `engineering:runtime-contracts` under
`decision:winter-rebrand/runtime-names`.

## Change

- Implement paired readers and writers for the approved file and environment names. Keep established precedence,
  bootstrap rules, credential sources and session keys. Rename development, test and CI variables with no alias.
- Have both Rust clients read the operator settings and the moved session file, and send `X-Winter-Door`; the hub
  accepts both door header spellings.
- Refuse conflicts before side effects. Preserve permissions and one writable configuration per root.
- Update host harness and mock fixture readers alongside fresh writers so neither misses the configured database.
- Update container filename detection, image defaults and health port resolution before enabling new writers.
- Rename the Compose image, site address and port variables in `packaging/docker/compose.yaml`, `.env.example` and the
  `Caddyfile`, interpolating the new name first. Add `packaging/docker/preflight.sh`, which resolves each pair from the
  shell and `.env` as Compose does and rejects a conflict, and have the install and upgrade guides run it before every
  `docker compose up`.
- Keep the keys inside the renamed files, including the hub's `hold.directory`.

## Acceptance

- `blizzard:config-contract` and `blizzard:component-test-scoped` cover missing, single, matching, malformed and
  conflicting sources. Errors identify the source without disclosing values or writing state.
- `fleet-cli:full` verifies the same login and saved session under either spelling, and the hub records the door from
  either header.
- `blizzard:service-test-scoped` and `blizzard-mock:unit-test-scoped` read freshly initialized roots and legacy
  fixtures. A mock fixture naming a database outside its root is refused under either spelling.
- `blizzard:image-smoke` sets only replacement names for a custom root and port. The probe reaches the actual listener
  and restart reuses the file without a second init. Repeat with supported old inputs.
- `blizzard:compose-smoke` runs `packaging/docker/preflight.sh` before `docker compose up`: it passes and the stack
  starts with replacement Compose names only, and it refuses a conflicting pair before any container starts.
- `blizzard:service-test-scoped` holds and releases a hub whose `hold.directory` is set in `winter-hub.toml`, through
  its `request.json` and `status.json`.

## Out of scope

- Worker identity variables and lease and tenant headers belong to `worker-identity`.
