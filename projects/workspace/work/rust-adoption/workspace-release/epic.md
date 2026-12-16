---
epic: rust-adoption/workspace-release
refinement: final
status: in-progress
external: github:paul-gross/winter#841
---

# Publish and install Workspace releases

Part of `initiative:rust-adoption`; product requirements live in [requirements.md](./requirements.md).

## The problem

An engineer joining a project needs the Workspace version the project selects. Without a published package for their
machine, they have to build that version and assemble the launcher's cache entry by hand. Before transferring the
repository, maintainers need to know that the launcher can install what the release workflow actually publishes.

## The outcome

Maintainers can rehearse a candidate on a public fork, install it on each supported target, and run it without affecting
official releases. After transfer they publish Workspace from its own repository using the release model established by
`winter`. An engineer fetches a prebuilt version with `winter install workspace <version>` and runs the selected version
through `winter workspace` or invokes `winter-workspace` directly.

## Depends on

- `epic:platform/release-automation`
- `epic:platform/launcher-shim`
- `epic:platform/component-install` for installation through `winter install`.

## What this epic is not

- The one-time review of Python feature parity for `milestone:rust-workspace-parity`.
- Implementing the launcher, version selection, downloads, or cache management. Platform owns those operations.
