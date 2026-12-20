---
name: server-switch
code:
  - blizzard/src/blizzard/hub/config.py::HubConfig
  - blizzard/src/blizzard/hub/config_keys.py::HUB_REGISTRY
  - blizzard/src/blizzard/hub/app.py::build_hosted_app
---

# The `[mcp]` table and the rollout flag

Adds the keys of spec [System](../spec.md#system) and the hub flag `mcp-server` that keeps the epic dark until it is
whole (`decision:mcp-server/rollout-flag`). Nothing reads the settings yet but the checks at start.

## Change

- The flag registry gains `mcp-server`, scope `hub`, default off.
- The hub reads `mcp.enabled`, `mcp.public_url`, and `mcp.listen`, each guarded by the flag, with the spec's defaults.
- With `enabled`, the hub refuses to start on each configuration the spec lists, naming the key at fault, and logs the
  warning about a loopback `listen` with no `trusted_proxies`.
- The configuration contract and `docs/deployment/hub-settings.md` gain the three keys.

## Acceptance

- Each refused configuration stops the hub with the key named, whether sign-in is on or off, and each address defaults
  to the other when `listen` is unset (`blizzard:unit-test-scoped`).
- With the flag off, an `[mcp]` table is validated, read as absent, and warned about (`blizzard:unit-test-scoped`).
- The flag, the keys, and their entries are declared (`blizzard:flag-lifecycle`, `blizzard:config-contract`,
  `blizzard:docs-references`).
