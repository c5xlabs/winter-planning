---
name: cross-daemon-accounts
depends-on:
  - hub-settings-accounts
  - host-settings-accounts
code:
  - blizzard/src/blizzard/hub/config_keys.py::HUB_REGISTRY
  - blizzard/src/blizzard/runner/config_keys.py::HOST_REGISTRY
external: github:paul-gross/blizzard#2784
---

# Offline cutoff pair account

Writes the rule between the hub's offline cutoff and the runner's tick into both sides' entries
([inventory.md](../spec/inventory.md) §Hub and runner values that depend on each other). Completes the offline pair of
`engineering:cross-daemon-accounts`. `epic:advanced-mocking` delivered `runner_offline_after_seconds`
(`decision:advanced-mocking/offline-cutoff-setting`).

## Change

- §Pairs gains `runner_offline_after_seconds` and `tick_seconds`; each one's entry states that the runner must check in
  more often than the hub calls it offline, and links to the other.
- Neither daemon checks the other's value (`decision:config/sweep/hub-settings-runners-follow`).

## Acceptance

- The pair's entries link each other, and the guard passes: `blizzard:docs-references`.
- The change note is present: `blizzard:change-notes`.
