---
epic: monorepo-foundation/moon-adoption
refinement: outline
status: planned
---

# Adopt Moon on the existing checkout

Part of `initiative:monorepo-foundation`.

## The problem

An engineer checking a change from a fresh checkout must piece together the commands CI uses and the order in which it
runs them. Building the runner panel against a stale generated client can make the wrong change look good.

## The outcome

An engineer uses Mise to install the pinned tools and Moon to run the existing Python, Angular, and Playwright tasks
from their current directories. Local commands and CI use the same build steps and produce the same Python wheel with
both panels embedded.

The first path to prove runs from the runner's OpenAPI document through TypeScript client generation and the Angular
runner panel build to an existing UI test. A warm build restores the correct panel assets, and a change to a relevant
contract, lockfile, or tool version invalidates the affected outputs.
