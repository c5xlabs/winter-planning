---
epic: workspace-dashboard/overview
refinement: outline
status: planned
---

# Inspect the workspace without losing your place

Part of `initiative:workspace-dashboard`; product requirements live in [requirements.md](./requirements.md).

## The problem

An engineer comparing work across environments has to remember which checkout is dirty, which remote each worktree
tracks, and whether an environment's services are up. Running status commands one after another loses that context, and
a view that goes blank after a bad configuration edit, or keeps showing another repository's old details, is worse than
no view at all.

## The outcome

The engineer opens a live overview of every environment, worktree, and standalone repository, moves to the one that
looks wrong, and sees the evidence behind its row. The overview keeps up as the workspace changes, says when what it
shows is stale, and keeps a session history of failures, so a broken refresh can be understood without being rerun.

## Depends on

- `epic:parallel-workspaces/workspace-configuration`
- `epic:parallel-workspaces/repository-catalog`

Environment rows integrate `epic:parallel-workspaces/environment-lifecycle` and
`epic:parallel-workspaces/coordinated-git`, and service observations consume
`epic:running-environments/service-orchestration`. These are capability-level integrations: a repository overview can be
delivered before every lifecycle and provider capability is finished.
