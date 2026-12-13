---
epic: rust-hub-cli/connections
refinement: outline
status: delivered
---

# Maintain forge access without exposing secrets

Part of `initiative:rust-hub-cli`. Product requirements are in [requirements.md](./requirements.md).

## The problem

When a forge stops accepting changes, an operator needs to check the affected credential and rotate its secret without
copying the value into a command line or log.

## The outcome

Agents can inspect bindings and permissions, run a read-only check and update the affected access record.

## Depends on

`epic:rust-hub-cli/access`
