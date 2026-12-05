---
initiative: go-runner-daemon
refinement: outline
epics: []
---

# Go Runner Daemon

An operator can add a Go runner host to an existing Fleet installation.

## The problem

An operator evaluating a replacement runner needs to see it do real work without moving the jobs and state already held
on their Python hosts. A successful first run alone does not tell them whether they can leave the new host unattended.

## The outcome

An operator can provision a fresh Go host alongside Python hosts on the existing hub. It can claim work, run a supported
harness, report the result, and recover from a worker or daemon interruption. The host grows to serve multiple runners,
manage shared workspace environments, and provide the local controls operators rely on.

The Go daemon exports the runner API it serves to `projects/runner-api/` in Blizzard. The comparison with the Python
runner and the Rust CLI checks follow `epic:monorepo-foundation/openapi-comparison`.

## Left for later

Moving an existing Python host's identity, configuration, and local state to Go is a separate delivery outcome.
