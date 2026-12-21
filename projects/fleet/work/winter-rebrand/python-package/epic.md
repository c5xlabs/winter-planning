---
epic: winter-rebrand/python-package
refinement: final
status: in-progress
---

# Rename the Python package and its build

Part of `initiative:winter-rebrand`. Product requirements live in [requirements.md](./requirements.md).

## The problem

The Python distribution, imports and build tools all use the old product name. A contributor can make a source checkout
pass by accident when the previous package remains installed, then ship a wheel missing the board or prompts.

## The outcome

A contributor can build Winter Fleet from a clean checkout and install the resulting wheel on a clean machine. Operators
get the same functioning services and embedded applications. Operators run the services with `winter-fleet`. Their
existing `blizzard` commands still work for one release and say what to run instead, and no stored data or configuration
changes.

## Depends on

`epic:winter-rebrand/client-adoption` so live callers no longer select the Python package by executable name.

`epic:feature-removal/python-clients` comes after this epic: the live clients stay under the old command names and are
removed with them.
