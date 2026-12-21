---
epic: winter-rebrand/trace-names
refinement: outline
status: ready
---

# Name the traces after Winter

Part of `initiative:winter-rebrand`. Product requirements live in [requirements.md](./requirements.md).

## The problem

An operator who runs Winter Fleet still searches for `blizzard-hub` and `blizzard.chunk.id` to find what it did. A span
carries one service name, so the rename breaks saved queries, boards and triggers whenever it happens.

## The outcome

Traces carry Winter names, and the operator can map each old name to its new one. The break comes once, in the release
that already removes the old commands and settings, so nothing that moves the project or the running fleet waits for it.

## Depends on

- `epic:winter-rebrand/service-runtime` for the account of every command that emits spans.
- `epic:feature-removal/python-clients`, which removes the old command names in the same release.
