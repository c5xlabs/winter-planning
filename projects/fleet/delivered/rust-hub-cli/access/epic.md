---
epic: rust-hub-cli/access
refinement: outline
status: delivered
---

# Use an existing Hub identity

Part of `initiative:rust-hub-cli`. Product requirements are in [requirements.md](./requirements.md).

## The problem

An agent acting for an operator can address several hubs. A session used at the wrong origin can expose a credential or
change the wrong tenant.

## The outcome

The operator signs in once, can work from a headless shell and can revoke that session independently of other hubs.

## Depends on

`epic:fleet-cli-parity`
