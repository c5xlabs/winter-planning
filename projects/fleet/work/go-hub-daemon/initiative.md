---
initiative: go-hub-daemon
refinement: outline
epics: []
---

# Go Hub Daemon

An operator can move the hub of an existing fleet to Go while keeping the fleet usable.

## The problem

The hub holds the work and history operators rely on and is the service every runner reports to. A replacement only
helps when operators can bring their existing fleet over without starting its work and history again.

## The outcome

An operator can move an existing fleet to the Go hub with the state they need to keep operating. Supported runners, the
Hub CLI, and the existing Angular UI can connect through the transition. Operators have a rehearsed upgrade and recovery
path before moving a fleet they depend on.

The Go daemon exports the hub API it serves to `projects/hub-api/` in Blizzard. The comparison with the Python hub and
the Rust CLI checks follow `epic:monorepo-foundation/openapi-comparison`.
