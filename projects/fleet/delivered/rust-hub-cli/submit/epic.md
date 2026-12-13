---
epic: rust-hub-cli/submit
refinement: outline
status: delivered
---

# Prepare and admit work

Part of `initiative:rust-hub-cli`. Product requirements are in [requirements.md](./requirements.md).

## The problem

An agent turning tracker references into work must know whether they form one chunk, whether another chunk owns them and
when the work becomes claimable.

## The outcome

Agents can create or ingest work, group it, set its execution defaults, wire prerequisites and control readiness.

## Depends on

`epic:rust-hub-cli/access`
