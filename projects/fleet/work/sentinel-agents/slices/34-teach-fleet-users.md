---
name: teach-fleet-users
external: github:c5xlabs/winter-fleet#3205
depends-on:
  - own-commands
---

# Guidance for agents that use a fleet

Adds sentinels to what agents read when they use Winter Fleet from another workspace. Serves `product:manage-sentinels`
and `product:acts-within-access`. Sources [surfaces.md](../spec/surfaces.md#cli) and
[definition.md](../spec/definition.md#the-file).

## Change

- `blizzard-usage` gains a page on defining, waking, pausing, and reading a sentinel from the CLI, and on choosing a
  role for its identity.
- The proposal review and gardening workflows say that a sentinel may have answered or reported already, and where to
  look.

## Acceptance

- The pages pass the repository's own `dprint check` and `rumdl check .`, and every command named is in the hub client's
  inventory (`blizzard-usage/CONTRIBUTING.md`, `fleet-cli:slice`).
