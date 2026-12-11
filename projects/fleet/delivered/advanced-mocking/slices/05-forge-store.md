---
name: forge-store
external: github:paul-gross/blizzard#2592
depends-on:
  - forge-seed-routes
code:
  - blizzard-mock/src/blizzard_mock/forge/internal/state_store.py::InMemoryForgeState
  - blizzard-mock/src/blizzard_mock/forge/internal/lever_store.py::InMemoryLeverStore
  - blizzard-mock/src/blizzard_mock/forge/internal/check_store.py::InMemoryCheckRunStore
  - blizzard-mock/src/blizzard_mock/forge/internal/status_store.py::InMemoryStatusStore
  - blizzard-mock/src/blizzard_mock/forge/internal/app_registry.py::InMemoryAppRegistry
  - blizzard-mock/src/blizzard_mock/forge/config.py::ForgeConfig
  - blizzard-mock/src/blizzard_mock/forge/app.py::create_app
---

# Forge state that outlives a restart

Builds the forge's persistence in spec [Mock forge seed routes](../spec/fixture-format.md#mock-forge-seed-routes),
delivering the mock forge's part of `product:one-world`'s restart bullet. It persists the seed keys and counters
`forge-seed-routes` introduced. A forge started without `BZ_FORGE_RUNTIME` keeps its state in memory, as every forge
does today, so no feature env changes until its workspace sets the variable.

## Change

- With `BZ_FORGE_RUNTIME` set, the forge holds its issues, pull requests, comments, labels, check runs, commit status
  histories, GitHub App installations and tokens, levers, seed keys, and each repository's counter in
  `$BZ_FORGE_RUNTIME/forge.db`, a sqlite file, behind the store interfaces it uses today.
- The request journal and the rate-limit ledger stay in memory.
- `/_seed/reset` empties the persisted state.

## Acceptance

- A forge started with `BZ_FORGE_RUNTIME`, given an issue with comments and labels, an open pull request with checks
  pending, a merged pull request, a commit status, and an App installation, then restarted, serves each of them
  unchanged; the open pull request still reads `mergeable_state: blocked`, and the next issue takes the next number
  (`blizzard-mock:unit-test-scoped`).
- After a restart, the request journal and the rate-limit ledger are empty.
- `/_seed/reset` followed by a restart brings none of the state back.
- A forge started without the variable writes nothing to disk, and the existing forge suite passes unchanged
  (`blizzard-mock:unit-test`).

## Out of scope

- Setting `BZ_FORGE_RUNTIME` in feature envs: `env-up-shell`.
