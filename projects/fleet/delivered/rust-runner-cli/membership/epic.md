---
epic: rust-runner-cli/membership
refinement: outline
status: delivered
---

# Maintain runners on a registered host

Part of `initiative:rust-runner-cli`. Product requirements are in [requirements.md](./requirements.md).

## The problem

A host operator rotating a token or adding a runner must know which registration will change without editing the store
or leaking the new credential.

## The outcome

Agents can add or retire a runner and supply its replacement token through the live host.

## Depends on

`epic:rust-runner-cli/status`
