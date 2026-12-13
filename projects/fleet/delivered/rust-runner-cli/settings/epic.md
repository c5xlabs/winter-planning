---
epic: rust-runner-cli/settings
refinement: outline
status: delivered
---

# Configure a live host and its workspaces

Part of `initiative:rust-runner-cli`. Product requirements are in [requirements.md](./requirements.md).

## The problem

A change intended for one runner can affect the whole host. A prompt edit against the wrong workspace can then reach
every new worker.

## The outcome

Agents can update the live host’s settings, subscription and workspace records and change which prompt a workspace uses.

## Depends on

`epic:rust-runner-cli/status`
