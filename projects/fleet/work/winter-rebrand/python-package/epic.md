---
epic: winter-rebrand/python-package
refinement: final
status: ready
---

# Rename the Python package and its build

Part of `initiative:winter-rebrand`. Product requirements live in [requirements.md](./requirements.md).

## The problem

The Python distribution, imports and build tools all use the old product name. A contributor can make a source checkout
pass by accident when the previous package remains installed, then ship a wheel missing the board or prompts.

## The outcome

A contributor can build Winter Fleet from a clean checkout and install the resulting wheel on a clean machine. Operators
get the same functioning services and embedded applications. The package change alone asks nothing of existing client
scripts or stored data.

## Depends on

- `epic:winter-rebrand/client-adoption` so live callers no longer select the Python package by executable name.
- `epic:winter-rebrand/automation-hold` for the hold the renamed build must keep.
