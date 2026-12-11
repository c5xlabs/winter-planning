---
epic: agent-ready-operation/artifact-space
refinement: final
status: delivered
external: github:paul-gross/winter#727
---

# Give generated work a configurable home

Part of `initiative:agent-ready-operation`; product requirements live in [requirements.md](./requirements.md).

## The problem

An engineer moving between coding harnesses loses generated reviews, scores, or workflow notes when each tool assumes
its own hidden output directory. A path hardcoded into one harness's home also mixes generated work with deliverables
and makes it hard to move either.

## The outcome

A person or tool runs `winter space scores` and gets one absolute directory for that kind of artifact, under the
workspace's `.winter` directory unless configuration moves the root or the kind. Nothing is created: the caller makes
the directory when it writes there. The command behaves as the reference tool's, except that a kind with a trailing line
break is refused.

## Depends on

- `epic:parallel-workspaces/workspace-configuration`, which reads `[space]`
- `epic:agent-ready-operation/extension-management`, whose exclude lines specify and build `space_dir`, the lookup
  `winter space` prints
- `epic:parallel-workspaces/component-runtime`, whose command surface and output formats already fix
  `winter space KIND`, its one-line stdout, and `SpaceError`

## What this epic is not

Resolving a directory does not declare ownership of its contents or grant permission to delete them. Declared clean
actions and their safety belong to `epic:running-environments/resource-provisioning`.
