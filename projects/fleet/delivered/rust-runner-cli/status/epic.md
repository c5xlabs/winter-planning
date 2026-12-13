---
epic: rust-runner-cli/status
refinement: outline
status: delivered
---

# Inspect and exercise a running host

Part of `initiative:rust-runner-cli`. Product requirements are in [requirements.md](./requirements.md).

## The problem

When the Hub stops hearing from a machine, the operator needs to know which runner holds work and whether the host can
still run its harness.

## The outcome

Agents can inspect a selected runner, check its harness and request one pass from the already running host.

## Depends on

`epic:fleet-cli-parity`
