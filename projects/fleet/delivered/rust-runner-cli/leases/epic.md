---
epic: rust-runner-cli/leases
refinement: outline
status: delivered
---

# Carry a worker assignment across sessions

Part of `initiative:rust-runner-cli`. Product requirements are in [requirements.md](./requirements.md).

## The problem

A resumed worker needs the question that stopped the last session, the answer and any binding operator notes. Acting
through an operator login instead would lose the assignment’s authority boundary.

## The outcome

A worker can recover the context of its lease, ask for a decision and report liveness and session exit through its
injected interface.

## Depends on

`epic:fleet-cli-parity`
