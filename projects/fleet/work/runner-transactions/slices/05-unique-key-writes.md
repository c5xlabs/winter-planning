---
name: unique-key-writes
code:
  - blizzard/src/blizzard/runner/store/internal/host_graph_artifact_store.py::GraphArtifactStore
  - blizzard/src/blizzard/runner/store/internal/token_store.py::TokenStore.record_lease_token
  - blizzard/src/blizzard/runner/store/internal/host_workspace_prompt_store.py::WorkspacePromptStore
---

# Unique-key writes

Makes the three first writes that lose a key race on Postgres settle on the key instead of raising. Delivers the
unique-key rows of `engineering:decisions-covered`. Spec [locks.md](../spec/locks.md#decisions-and-their-cover).

## Change

- The graph artifact rows insert under a savepoint and read an `IntegrityError` as present, as the counter seam does.
- The lease token re-mint and the workspace prompt set update, else insert under a savepoint, and a writer losing the
  insert updates, in place of delete then insert and select then insert.

## Acceptance

- With a row for the key inserted on another connection after the write's select or update misses and before its insert,
  each of the three writes settles on the key without raising `IntegrityError`: the graph artifact keeps the row, the
  token and prompt end as the second writer's (`blizzard:component-test`).
- The full crash sweep passes, and the crash-point id guard passes unchanged (`blizzard:crash-sweep`,
  `blizzard:unit-test`).

## Out of scope

- The two-connection race on Postgres, which `postgres-proof` drives.
