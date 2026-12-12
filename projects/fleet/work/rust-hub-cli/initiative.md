---
initiative: rust-hub-cli
refinement: outline
epics:
  - access
  - governance
  - projects
  - connections
  - settings
  - registry
  - queue
  - submit
  - direct-work
  - automation
  - findings
  - diagnostics
---

# Rust Hub CLI

Agents can operate a running Hub from `winter hub` with the same HTTP command surface as Blizzard.

## The problem

Agents use the Python CLI to administer the fleet as well as direct work. If the replacement can only read the queue,
operators still need a second client to change access, repair a binding or answer a worker.

## The outcome

`epic:rust-hub-cli/access` binds the caller to the right hub. Administrators use `epic:rust-hub-cli/governance` for
membership and `epic:rust-hub-cli/registry` for runner eligibility. `epic:rust-hub-cli/connections` maintains forge
access, `epic:rust-hub-cli/projects` ties it to project work and `epic:rust-hub-cli/settings` governs configuration and
priority.

An agent can inspect work with `epic:rust-hub-cli/queue`, prepare it with `epic:rust-hub-cli/submit` and intervene with
`epic:rust-hub-cli/direct-work`. `epic:rust-hub-cli/automation` manages scheduled runs. `epic:rust-hub-cli/findings`
follows up on their results, while `epic:rust-hub-cli/diagnostics` lets operators investigate missing evidence.

## Stance

`epic:fleet-cli-parity` defines the HTTP boundary and the existing agent contract. Hub commands act through the caller’s
Hub session and never need a Runner installation. The client starts from the Python-generated spec. The same Rust binary
runs against the Go service before generation switches under `epic:monorepo-foundation/openapi-comparison`.
