---
epic: rust-hub-cli/queue
refinement: outline
status: delivered
---

# Inspect work and order both queues

Part of `initiative:rust-hub-cli`. Product requirements are in [requirements.md](./requirements.md).

## The problem

A project-filtered queue can hide work ahead of a change. An agent that treats a filtered position as a global one can
move unrelated work.

## The outcome

Agents can follow a chunk from backlog to delivery and move it against the correct whole-list order.

## Depends on

`epic:rust-hub-cli/access`
