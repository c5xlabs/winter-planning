---
initiative: feature-removal
refinement: outline
epics:
  - graph-retries
  - default-delivery
  - opencode-1
  - model-defaults
  - python-clients
---

# Feature removal

Features nobody uses, or that turned out not to be useful, are deprecated and later removed.

## The problem

An operator looking for the one setting or command they need has to read past others that nobody uses. Each of those
still appears on the board, in the CLI, and in the documentation, and whoever changes the fleet still has to keep it
working and tested. The cost is paid every day for features that give nothing back.

## The outcome

The operator sees only what is useful, and the people and agents building the fleet maintain only that. Each feature to
be removed, or group of features that only make sense together, is an epic here, so one can be dropped or kept without
holding up the rest. `epic:feature-removal/graph-retries` takes the retry limit out of graphs and leaves it to the
runner, and `epic:feature-removal/default-delivery` turns the fixed default graph name into a setting.
`epic:feature-removal/opencode-1` ends support for a harness version the fleet has moved off, and
`epic:feature-removal/model-defaults` leaves the choice of model and effort to the graph.
`epic:feature-removal/python-clients` drops the Python commands that `winter hub` and `winter runner` replaced.

## Stance

- Deprecate first and remove in a later release. Someone who does rely on a feature learns it is going, and what to use
  instead if anything replaces it, before it disappears.
- An epic is delivered when its feature is gone, not when it is deprecated.
