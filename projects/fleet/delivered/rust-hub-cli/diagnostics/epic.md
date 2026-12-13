---
epic: rust-hub-cli/diagnostics
refinement: outline
status: delivered
---

# Diagnose activity and recover exports

Part of `initiative:rust-hub-cli`. Product requirements are in [requirements.md](./requirements.md).

## The problem

When a report is incomplete, an operator needs to locate the missing segment and know how much of a replay succeeded
before choosing a recovery window.

## The outcome

Agents can inspect events and transcripts, recompute analytics and recover trace or dataset exports through the Hub.

## Depends on

`epic:rust-hub-cli/access`
