---
epic: feature-removal/graph-retries
refinement: outline
status: planned
---

# Retries leave the graph

Part of `initiative:feature-removal`; its requirements are inline below.

## The problem

Anyone reading or writing a graph meets a retry limit on every runner node, and it nearly always says the same thing:
two retries, then escalate. Two is already what a runner does when the graph says nothing, and escalating is the only
ending a graph may name. The reader has to check each one to learn that it changes nothing.

The retries themselves are worth keeping. Few steps fail, but most that do succeed on another try without the operator
hearing about it.

## The outcome

Graphs no longer mention retries. A failed step is still tried again and still reaches the operator when its tries run
out, and how many retries it gets is a setting on the runner: two unless the operator changes it.

## What this epic is not

- A change to what counts as a failure, or to what happens once retries run out.
- A replacement for setting the limit per node. A runner's limit covers every node it runs.

## Requirements

### The runner sets the retry limit (product:runner-retry-limit)

An operator who wants failed steps tried more or fewer times changes one setting on the runner, as they can today, and
that setting alone decides the limit once graphs can no longer carry one.

Acceptance:

- A runner whose setting was never changed retries a failed step twice before escalating.
- An operator raises the limit from 2 to 3 without restarting the runner, and steps the runner starts afterwards get
  three retries.

### Warning before removal (product:graph-retries-deprecated)

A graph author who still sets a retry limit learns that it is going, and where the limit lives now, at least one release
before it stops working.

Acceptance:

- Minting a graph that sets retries succeeds, with a warning that names the node and the runner setting.
- Until the removal, a graph's own limit still applies.
- The graphs Blizzard ships set no retries, and the board's graph views no longer show them.

### Graphs cannot set retries (product:graph-retries-removed)

Once removed, a retry limit in a graph is refused rather than ignored, so an author never believes in a limit that does
nothing.

Acceptance:

- Minting a graph that sets retries is refused, with a message that names the node and the runner setting.
- A graph minted earlier with its own limit keeps running, under the runner's limit.
