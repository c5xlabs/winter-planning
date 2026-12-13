---
epic: rust-runner-cli/artifacts
refinement: outline
status: delivered
---

# Publish the outputs of a leased step

Part of `initiative:rust-runner-cli`. Product requirements are in [requirements.md](./requirements.md).

## The problem

An agent can see the name of a required artifact before it is published. Treating a staged file as delivered or a commit
declaration as a push can cause the next step to consume the wrong result.

## The outcome

Workers can read the correct scoped input, stage an asset, verify it and declare the commit produced in a held
environment.

## Depends on

`epic:rust-runner-cli/leases`
