---
epic: rust-hub-cli/direct-work
refinement: outline
status: delivered
---

# Steer a live chunk and answer waiting agents

Part of `initiative:rust-hub-cli`. Product requirements are in [requirements.md](./requirements.md).

## The problem

An agent can mistake a worker question for a gate decision or restart work that only needed an answer. These actions
have different consequences for the running session.

## The outcome

Operators can answer the correct wait, interrupt or release work and distinguish a future migration from an immediate
restart.

## Depends on

`epic:rust-hub-cli/access`
