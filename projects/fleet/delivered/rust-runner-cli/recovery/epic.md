---
epic: rust-runner-cli/recovery
refinement: outline
status: delivered
---

# Recover a session held on a runner

Part of `initiative:rust-runner-cli`. Product requirements are in [requirements.md](./requirements.md).

## The problem

A stuck chunk may have a live session and unshipped evidence on the runner. Releasing it to the Hub can lose the
operator’s chance to repair it in place.

## The outcome

Operators can inspect the runner’s transcripts, take over a session, return it to the same runner and replay traces.

## Depends on

`epic:rust-runner-cli/status`
