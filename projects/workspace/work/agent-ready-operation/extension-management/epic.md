---
epic: agent-ready-operation/extension-management
refinement: final
status: in-progress
external: github:paul-gross/winter#560
---

# Keep an extension's contributions in step with its declaration

Part of `initiative:agent-ready-operation`; product requirements live in [requirements.md](./requirements.md). Supports
context delivery and the harness context entry point.

## The problem

When an engineer adds an extension, opts one out, or changes adoption, its exclude rules and context rows have to
follow. Today stale entries stay after the configuration changes, and nothing reports what a run added or withdrew.

## The outcome

The engineer can reconcile the declared extension set and read in each run's report which exclude rules and context rows
were added or withdrawn. Disabling an extension does not delete its repository or silently execute cleanup.

## Depends on

- `epic:parallel-workspaces/workspace-configuration`
- `epic:parallel-workspaces/workspace-bootstrap`
- `epic:agent-ready-operation/extension-declarations`

## Left for later

`epic:agent-ready-operation/extension-declarations` owns which repositories are extensions and what their manifests
declare. `epic:agent-ready-operation/harness-projection` projects and withdraws skills and agents, and
`epic:agent-ready-operation/agent-model-resolution` checks agent overrides, each in its own step of the same run.
`epic:agent-ready-operation/executable-extensions` owns running hooks and checks.
`epic:agent-ready-operation/context-navigation` owns the built-in framework context and its addressing.
`epic:agent-ready-operation/dependency-graph` owns graph inspection and `epic:agent-ready-operation/context-quality`
owns reference/dependency lint rules.

## What this epic is not

- Deleting a disabled extension's repository, writable assets, or external resources.
