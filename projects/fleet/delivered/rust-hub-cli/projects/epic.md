---
epic: rust-hub-cli/projects
refinement: outline
status: delivered
---

# Connect work sources and landing repositories

Part of `initiative:rust-hub-cli`. Product requirements are in [requirements.md](./requirements.md).

## The problem

An agent preparing a change needs to know which project owns its source and which repository must land first. Names can
change while scripts still use an earlier slug.

## The outcome

Agents can identify and maintain the project, its sources and repositories, including branch overrides and landing
order.

## Depends on

`epic:rust-hub-cli/access`
