---
epic: monorepo-foundation/openapi-comparison
refinement: outline
status: planned
---

# Compare the APIs served by Python and Go

Part of `initiative:monorepo-foundation`. Supports the client cutovers in `initiative:rust-hub-cli` and
`initiative:rust-runner-cli`.

## The problem

An engineer trying a Rust CLI against a Go daemon needs to see which operations or response shapes differ from the
Python service. If the engineer switches server and regenerates the client at the same time, a failure is harder to
trace to either change.

## The outcome

The Python exporters write to `projects/blizzard-hub-api/` and `projects/blizzard-runner-api/`. The Go exporters write
to `projects/hub-api/` and `projects/runner-api/`. These are four spec projects in the Blizzard code repository. CI
checks that each generated spec matches its implementation and compares each Go spec with its Python counterpart so
reviewers can see missing operations or changed inputs and responses.

The Hub and Runner Rust CLIs each start with their Python-generated spec. Engineers exercise the same CLI binary and
scenarios against Python and Go before switching client generation, then rerun the CLI tests with the Go-generated
client. The hub and runner can switch independently as their supported workflows pass.

## Depends on

`epic:monorepo-foundation/flat-project-layout` provides the home for each generated spec.
