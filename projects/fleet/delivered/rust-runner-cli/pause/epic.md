---
epic: rust-runner-cli/pause
refinement: outline
status: delivered
---

# Control new work on one runner

Part of `initiative:rust-runner-cli`. Product requirements are in [requirements.md](./requirements.md).

## The problem

A maintenance window can disappear when a runner starts a new worker. A separate usage floor can keep that runner idle
even after maintenance ends.

## The outcome

Operators can pause or resume starts and clear a specific usage floor without restarting the daemon.

## Depends on

`epic:rust-runner-cli/status`
