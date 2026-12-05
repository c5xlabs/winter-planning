---
initiative: rust-runner-cli
refinement: outline
epics: []
---

# Rust Runner CLI

An operator on a runner host can inspect and control the running daemon through `winter runner`.

## The problem

An operator investigating a stalled job needs to see what the runner on that machine is holding, even when the hub is
unreachable. Those commands currently ship with the Python daemon, so adopting a new client goes hand in hand with
installing the Python runtime package.

## The outcome

Operators can install the Runner CLI through Winter and use it with a running Python host. They can select a local
runner, read its status and settings, and send the controls the daemon exposes. Scripts can rely on documented output
and exit codes as hosts move to the Go daemon.

The CLI starts from the spec exported by the Python runner. The same CLI binary is exercised against the Go runner
before client generation switches to the Go-generated spec, using `epic:monorepo-foundation/openapi-comparison`.

## Stance

The CLI talks to the running daemon through its API. Starting the daemon and migrating its local store belong to the
daemon's tooling.
