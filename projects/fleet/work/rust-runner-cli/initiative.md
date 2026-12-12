---
initiative: rust-runner-cli
refinement: outline
epics:
  - status
  - pause
  - membership
  - settings
  - recovery
  - leases
  - artifacts
  - worker-evidence
---

# Rust Runner CLI

Operators and leased agents can use `winter runner` with an existing Runner daemon.

## The problem

A machine may serve several runners. The agent operating that machine and the agent working inside a lease reach the
same daemon with different authority. A client that serves only one of them leaves Python in the other workflow.

## The outcome

`epic:rust-runner-cli/status` identifies a live runner and checks its health. `epic:rust-runner-cli/pause` controls new
starts, `epic:rust-runner-cli/membership` manages registrations and `epic:rust-runner-cli/settings` maintains workspace
and subscription records. `epic:rust-runner-cli/recovery` lets an operator take over a held session.

For an assigned worker, `epic:rust-runner-cli/leases` carries context and questions across sessions.
`epic:rust-runner-cli/artifacts` handles declared inputs and outputs. `epic:rust-runner-cli/worker-evidence` exposes the
findings and usage the lease permits.

## Stance

`epic:fleet-cli-parity` defines the HTTP boundary and the existing agent contract. Only live HTTP paths are in scope,
including HTTP over the host socket. `runner start` clears a pause. Neither a tick nor a missing socket starts a daemon.
The client starts from the Python-generated spec. The same Rust binary runs against the Go service before generation
switches under `epic:monorepo-foundation/openapi-comparison`.
