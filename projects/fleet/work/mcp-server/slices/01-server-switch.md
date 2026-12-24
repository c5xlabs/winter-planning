---
name: server-switch
code:
  - blizzard/src/winter_fleet/hub/config.py::HubConfig
  - blizzard/src/winter_fleet/hub/config_keys.py::HUB_REGISTRY
  - blizzard/src/winter_fleet/hub/app.py::build_hosted_app
---

# The `[mcp]` table and the rollout flag

Adds the key of spec [System](../spec.md#system) and the hub flag `mcp-server` that keeps the epic dark until it is
whole (`decision:mcp-server/rollout-flag`). Nothing reads the key yet but the check at start.

## Change

- The flag registry gains `mcp-server`, scope `hub`, default off.
- The hub reads `mcp.enabled`, guarded by the flag, off by default.
- With `enabled`, the hub refuses to start on each `public_url` the spec lists, naming the key.
- The configuration contract gains the key, read at start. `operator-guide` documents it.

## Acceptance

- Each refused configuration stops the hub with the key named, whether sign-in is on or off
  (`blizzard:unit-test-scoped`).
- With the flag off, an `[mcp]` table is validated, read as absent, and warned about (`blizzard:unit-test-scoped`).
- The flag, the key, and its entry are declared (`blizzard:flag-lifecycle`, `blizzard:config-contract`).
