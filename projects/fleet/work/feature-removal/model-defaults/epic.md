---
epic: feature-removal/model-defaults
refinement: outline
status: planned
---

# Model and effort belong to the graph

Part of `initiative:feature-removal`; its requirements are inline below.

## The problem

An operator can give a single chunk a default model and effort, and can give a routine the same two values to copy onto
every chunk it starts. But a chunk passes through many steps, and planning, building, and reviewing do not want the same
model working at the same effort. The graph already chooses for each step, and its choice wins, so on a graph that makes
those choices the chunk's values do nothing. On one that does not, they put every step on the same footing. Either way
the operator is offered a control that does not do what it appears to.

## The outcome

The graph says which model and effort each step uses, and the runner's own defaults cover what the graph leaves out. A
chunk and a routine no longer carry either.

## What this epic is not

- A change to choosing a harness. An operator can still say which harness a chunk, or a routine's chunks, should run on.
- A change to how a graph names models and effort, or to the model names and defaults set on a runner.

## Requirements

### Warning before removal (product:model-defaults-deprecated)

An operator who still sets a default model or effort learns that it is going, and that the graph is where to set it, at
least one release before it stops working.

Acceptance:

- Setting either value on a chunk or a routine still works, with a warning that names the graph as its replacement.
- Minting a graph with a route that changes the chunk's default model still works, with a warning that names the route.
- The upgrade notes say how to find the chunks and routines that still carry a value.

### Chunks and routines carry no model or effort (product:model-defaults-removed)

Once removed, a default model or effort is refused rather than ignored, and the board no longer offers it.

Acceptance:

- Setting either value on a chunk or a routine is refused, with a message that says to set it in the graph.
- Minting a graph with a route that changes the chunk's default model is refused, with a message that names the route.
- A routine that carried a value keeps running on its schedule without it.
- A step whose graph names no model or effort uses the runner's defaults.
