---
epic: rust-runner-cli/worker-evidence
refinement: outline
status: delivered
---

# Read evidence within an assigned run

Part of `initiative:rust-runner-cli`. Product requirements are in [requirements.md](./requirements.md).

## The problem

A worker investigating a finding needs the evidence tied to its assignment. An unrestricted Hub query may return
unrelated projects or a different time window.

## The outcome

Workers can inspect scopes, findings and proposals and query usage through the lease that authorized the work.

## Depends on

`epic:rust-runner-cli/leases`
