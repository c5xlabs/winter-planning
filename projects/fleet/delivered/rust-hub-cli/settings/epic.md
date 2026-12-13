---
epic: rust-hub-cli/settings
refinement: outline
status: delivered
---

# Apply configuration and priority policy

Part of `initiative:rust-hub-cli`. Product requirements are in [requirements.md](./requirements.md).

## The problem

A fleet-wide change made at tenant scope leaves other tenants unchanged. A tenant default changed at hub scope can
affect teams that never requested it.

## The outcome

Agents can preview and apply documents, audit revisions and adjust urgency policy at the intended scope.

## Depends on

`epic:rust-hub-cli/access`
