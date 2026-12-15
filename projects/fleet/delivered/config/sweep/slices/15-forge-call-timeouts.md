---
name: forge-call-timeouts
depends-on:
  - settings-reference
code:
  - blizzard/src/blizzard/hub/forge/internal/github_landing.py::GitHubLanding
  - blizzard/src/blizzard/hub/forge/registry.py::ForgeBinding
  - blizzard/src/blizzard/hub/forge/registry.py::ForgeRegistry
  - blizzard/src/blizzard/hub/domain/config/forges.py::ForgeFields
external: github:paul-gross/blizzard#2771
---

# Forge call timeouts

Makes the forge's call timeout and retry waits forge fields ([records.md](../spec/records.md)). Delivers part of
`product:constants-promoted` and `engineering:record-field-default`.

## Change

- `attempt_timeout_seconds` and `retry_delays_seconds` on the forge record, nullable, defaults `30.0` and `[1.0, 3.0]`,
  carried end to end: the record's API and wire models, both config document versions' entries and export paths, its CLI
  option with a `--clear` form, its setup form, an allowance in `contracts/compat/allowances.toml`, a change note, its
  account in the record's deployment page, and a row in the knob list; `forges` gains two nullable columns in one hub
  revision.
- `ForgeBinding` carries both, filled by `ForgeRegistry._build_current`; `GitHubLanding._send` and `_attempt` read them
  in place of the constants. An edit moves `forge_revision`, so the next use rebuilds the adapter.
- An empty delay list means one attempt and no retry.

## Acceptance

- A forge call outliving the configured timeout fails, and an unavailable forge is retried after the configured waits:
  `blizzard:unit-test-scoped`.
- Setting the fields on one forge leaves a second forge's calls at the defaults: `blizzard:unit-test-scoped`.
- Editing the forge rebuilds the adapter on its next use: `blizzard:unit-test-scoped`.
- No code reference to `ATTEMPT_TIMEOUT_SECONDS`, `RETRY_DELAYS_SECONDS` remains, and comments and tests naming it are
  updated: `blizzard:typecheck`.
- Export then apply round-trips both fields, and a record without it exports as today: `blizzard:component-test-scoped`.
- Clearing both fields returns the record to the default: `blizzard:component-test-scoped`.
- The CLI option sets both fields and its `--clear` form clears it: `blizzard:component-test-scoped`.
- The setup form carries the field: `web:unit-test-scoped`.
- The CLI and client contracts carry the change: `blizzard:cli-contract`, `web:client-drift`.
- The hub revision walks up and down: `blizzard:unit-test-scoped` on `test_migrations.py`; the store matches its schema:
  `blizzard:store-contract`, `blizzard:contract-drift`.
- The added fields are additive and the allowance is recorded: `blizzard:openapi-drift`, `blizzard:compat`.
- Each new key has its row and its account, and the knob list guard passes: `blizzard:docs-references`.
- The change note is present: `blizzard:change-notes`.
