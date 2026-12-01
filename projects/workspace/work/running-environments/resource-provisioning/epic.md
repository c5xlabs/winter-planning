---
epic: running-environments/resource-provisioning
refinement: final
status: in-progress
external: github:paul-gross/winter#431
---

# Prepare and clean an environment repeatably

Part of `initiative:running-environments`; product requirements live in [requirements.md](./requirements.md). Supports
runnable environments through declared dependency, resource, data, and cleanup operations.

## The problem

Engineers repeat setup across repositories and cannot tell which resources remain after a failed command. Removing
artifacts is also different from deleting worktrees or shared infrastructure, but the distinction is easy to miss.

## The outcome

The engineer can apply, reset, destroy, or clean declared targets, preview their reach, and receive a truthful account
of completed and remaining work. Base stage execution is usable without a service provider.

## Depends on

- `epic:running-environments/scope-environment`
- `epic:running-environments/service-orchestration`
- `epic:parallel-workspaces/environment-lifecycle`
- `epic:parallel-workspaces/nested-workspaces`

## Left for later

Handlers contributed by an extension manifest are left for later; `decision:workspace-provision-handlers` declares
handlers in the workspace configuration alone, so this epic reads no extension manifest.

## What this epic is not

- A transactional resource manager that can undo arbitrary external commands.
- A rewrite of user-authored setup programs or git-level worktree cleaning.
