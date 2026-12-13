---
epic: rust-hub-cli/registry
refinement: outline
status: delivered
---

# Manage the Hub registry of hosts and runners

Part of `initiative:rust-hub-cli`. Product requirements are in [requirements.md](./requirements.md).

## The problem

When a host moves, the operator must transfer its runners without accidentally revoking working identities or allowing a
retired runner to claim new work.

## The outcome

Agents can inspect the next claim, change eligibility, move runners between hosts and manage enrollment from the Hub.

## Depends on

`epic:rust-hub-cli/access`
