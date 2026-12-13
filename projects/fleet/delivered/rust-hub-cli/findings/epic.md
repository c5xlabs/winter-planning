---
epic: rust-hub-cli/findings
refinement: outline
status: delivered
---

# Reconcile findings and proposals after a run

Part of `initiative:rust-hub-cli`. Product requirements are in [requirements.md](./requirements.md).

## The problem

A reviewer acting on a recurring run must distinguish a finding that was fixed from one that was withdrawn, and know
which proposal already covers it.

## The outcome

Agents can trace results back to a run, update a finding’s disposition and assemble or decide proposals.

## Depends on

`epic:rust-hub-cli/access`
