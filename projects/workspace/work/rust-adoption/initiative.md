---
initiative: rust-adoption
refinement: outline
epics:
  - parity-validation
  - workspace-release
---

# Adopt the Rust workspace

Engineers need to know what changes when they switch from the Python tool to Rust Workspace.

## The problem

Before switching tools, an engineer needs to know which commands and providers still work, what changed, and how the
replacement handles failures. A successful installation alone cannot answer those questions.

## The outcome

`epic:rust-adoption/parity-validation` gives each capability epic a way to compare the Rust and Python tools in isolated
workspaces. `epic:rust-adoption/workspace-release` lets engineers install a published version with `winter install` and
run it through `winter workspace`. Engineers switch existing workspaces by hand, keeping their configuration and state
files under `decision:configuration-transition`.

## Stance

At `milestone:rust-workspace-parity`, the product owner checks each inventoried command, provider, and other capability
against the owning epic's results or an approved change under `decision:rough-parity`. The review includes refusals,
partial failures, and concurrent use. Under `decision:parity-review`, this is a one-time product review, independent of
the release workflow.
