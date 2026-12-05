---
initiative: rust-hub-cli
refinement: outline
epics: []
---

# Rust Hub CLI

An operator can use `winter hub` to inspect and manage a fleet from their own machine.

## The problem

An operator or script that only needs to query the queue or direct work still installs the Python Blizzard package.
Updating that client carries the packaging and runtime of the services it talks to.

## The outcome

Operators can install the Hub CLI through Winter independently of the Runner CLI and use it against the existing Python
hub. They can sign in, select their tenant and project, inspect the queue, and direct work. Scripts have documented
output and exit codes they can rely on as the hub implementation changes.

The CLI starts from the spec exported by the Python hub. The same CLI binary is exercised against the Go hub before
client generation switches to the Go-generated spec, using `epic:monorepo-foundation/openapi-comparison`.
