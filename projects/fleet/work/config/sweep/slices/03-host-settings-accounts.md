---
name: host-settings-accounts
depends-on:
  - settings-reference
code:
  - blizzard/src/blizzard/runner/config_keys.py::HOST_REGISTRY
external: github:paul-gross/blizzard#2759
---

# Host settings accounts

Writes the entry of every live host and runner key that has none, so the knob list's accounts are complete for the
runner ([resolution.md](../spec/resolution.md) §The knob list). Delivers part of `engineering:knob-account` and
`product:constant-inventory`.

## Change

- `docs/deployment/runner-settings.md` gains an entry, as [resolution.md](../spec/resolution.md) defines one, for every
  live host and runner key in the guard's `UNDOCUMENTED` set, and each leaves the set.

## Acceptance

- No host or runner key remains in `UNDOCUMENTED`, and the guard passes: `blizzard:docs-references`.
