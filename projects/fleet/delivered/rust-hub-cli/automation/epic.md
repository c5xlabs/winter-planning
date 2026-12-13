---
epic: rust-hub-cli/automation
refinement: outline
status: delivered
---

# Maintain graphs and scheduled work

Part of `initiative:rust-hub-cli`. Product requirements are in [requirements.md](./requirements.md).

## The problem

An agent changing a recurring check needs to know which graph and scope it will use. Replacing a chore rather than
editing it can discard the identity used to follow its runs.

## The outcome

Operators can publish graph definitions, bind routines to scopes, run them on demand and maintain recurring work.

## Depends on

`epic:rust-hub-cli/access`
