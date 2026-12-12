---
name: hub-settings-accounts
depends-on:
  - settings-reference
code:
  - blizzard/src/blizzard/hub/config_keys.py::HUB_REGISTRY
external: github:paul-gross/blizzard#2758
---

# Hub settings accounts

Writes the entry of every live hub key that has none, so the knob list's accounts are complete for the hub
([resolution.md](../spec/resolution.md) §The knob list). Delivers part of `engineering:knob-account` and
`product:constant-inventory`.

## Change

- `docs/deployment/hub-settings.md` gains an entry, as [resolution.md](../spec/resolution.md) defines one, for every
  live hub key in the guard's `UNDOCUMENTED` set, and each leaves the set.

## Acceptance

- No hub key remains in `UNDOCUMENTED`, and the guard passes: `blizzard:docs-references`.
