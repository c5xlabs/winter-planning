---
initiative: monorepo-foundation
refinement: outline
epics:
  - moon-adoption
  - flat-project-layout
  - affected-ci
  - openapi-comparison
---

# Blizzard monorepo foundation

Engineers can build, test, and compare Blizzard's components from one checkout while the Python release keeps shipping.

## The problem

An engineer changing the runner API needs to know whether the generated client, Angular panel, and tests still agree.
Today that knowledge lives across commands and CI jobs. As the Rust CLIs and Go daemons arrive, engineers also need to
find the code that owns a change, see which consumers it affects, and tell whether a replacement daemon is ready for
those consumers.

## The outcome

`epic:monorepo-foundation/moon-adoption` gives engineers the same build and check commands locally and in CI.
`epic:monorepo-foundation/flat-project-layout` gives each app, library, and API spec an obvious home while preserving
the existing Python release. `epic:monorepo-foundation/affected-ci` runs the suites a change can affect and keeps
parallel shards for the suites it selects. `epic:monorepo-foundation/openapi-comparison` makes the differences between
Python and Go visible and gives the CLI initiatives evidence for each client-generation switch.

## Stance

This work supports `initiative:rust-hub-cli`, `initiative:rust-runner-cli`, `initiative:go-runner-daemon`, and
`initiative:go-hub-daemon`. Python work and releases continue while they are built.
