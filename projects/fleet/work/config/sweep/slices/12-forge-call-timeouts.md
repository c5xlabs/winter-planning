---
name: forge-call-timeouts
code:
  - blizzard/src/blizzard/hub/forge/internal/github_landing.py::GitHubLanding
  - blizzard/src/blizzard/hub/forge/registry.py::ForgeBinding
  - blizzard/src/blizzard/hub/forge/registry.py::ForgeRegistry
  - blizzard/src/blizzard/hub/domain/config/forges.py::ForgeFields
---

# Forge call timeouts

Makes the forge's call timeout and retry waits forge fields ([records.md](../spec/records.md)). Delivers part of
`product:constants-promoted` and `engineering:record-field-default`.

## Change

- `attempt_timeout_seconds` and `retry_delays_seconds` on the forge record, nullable, defaults `30.0` and `[1.0, 3.0]`,
  carried end to end: the record's API and wire models, both config document versions' entries and export paths, its CLI
  option with a `--clear` form, its setup form, a nullable column in one hub revision, an allowance in
  `contracts/compat/allowances.toml`, a change note, and its account in the record's deployment page.
- `ForgeBinding` carries both, filled by `ForgeRegistry._build_current`; `GitHubLanding._send` and `_attempt` read them
  in place of the constants. An edit moves `forge_revision`, so the next use rebuilds the adapter.
- An empty delay list means one attempt and no retry.

## Acceptance

- A forge call outliving the configured timeout fails, and an unavailable forge is retried after the configured waits:
  `blizzard:unit-test-scoped`.
- Editing the forge rebuilds the adapter on its next use: `blizzard:unit-test-scoped`.
- Export then apply round-trips both fields: `blizzard:component-test-scoped`.
- The revision walks up and down and the allowance is recorded: `blizzard:store-contract`, `blizzard:compat`.
