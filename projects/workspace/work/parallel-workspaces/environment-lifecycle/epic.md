---
epic: parallel-workspaces/environment-lifecycle
refinement: final
status: in-progress
external: github:paul-gross/winter#269
---

# Give each task a safe feature environment

Part of `initiative:parallel-workspaces`; product requirements live in [requirements.md](./requirements.md). Supports
coordinated Git, nested workspaces, and isolated runtime through durable environment identity and worktrees.

## The problem

Engineers and agents need several tasks to coexist without editing source checkouts or sharing environment allocations.
Partial creation and unsafe teardown can strand worktrees, forget reservations, or remove a task's only copy of work.

## The outcome

The engineer can create and reconcile environment worktrees, inspect their identity and allocations, and retire them
with visible safety checks and recovery information. Structural creation remains distinct from runtime readiness.

## Depends on

- `epic:parallel-workspaces/workspace-configuration`
- `epic:parallel-workspaces/repository-catalog`
- `epic:parallel-workspaces/workspace-bootstrap`

## Left for later

Listing every existing checkout location — feature worktrees, standalones, and the workspace — belongs to
`epic:parallel-workspaces/repository-catalog`, which finds the environments present by the reference's rule that
`decision:parallel-workspaces/environment-lifecycle/discovery-authority` keeps. Runtime variable rendering belongs to
`epic:running-environments/scope-environment`; provision teardown and the service stop of `ws destroy` belong to
`epic:running-environments/resource-provisioning`, which stops services through
`epic:running-environments/service-orchestration`'s dispatch. Those integrations can land after structural lifecycle
without making the capabilities depend on one another in a cycle. Nested children's creation and teardown belong to
`epic:parallel-workspaces/nested-workspaces`, and the `on_env_init` and `on_env_destroy` hooks to
`epic:agent-ready-operation/executable-extensions`; each adds its step to `ws init` or `ws destroy` after this epic
lands.
