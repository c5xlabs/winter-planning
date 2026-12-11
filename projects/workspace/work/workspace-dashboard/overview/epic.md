---
epic: workspace-dashboard/overview
refinement: final
status: in-progress
external: github:paul-gross/winter#756
---

# Inspect the workspace without losing your place

Part of `initiative:workspace-dashboard`; product requirements live in [requirements.md](./requirements.md).

## The problem

An engineer comparing work across environments has to remember which checkout is dirty, which remote each worktree
tracks, and whether an environment's tmux session is up. Running status commands one after another loses that context,
and a view that goes blank after a bad configuration edit, or shows a repository it could not read as clean, is worse
than no view at all.

## The outcome

The engineer opens a live overview of every environment, worktree, and standalone repository, moves to the one that
looks wrong, and sees the evidence behind its row. The overview keeps up as the workspace changes, says when what it
shows is stale, and keeps a session history of failures, so a broken refresh can be understood without being rerun.

## Left for later

- Remappable keys: the overview's actions keep their default keys until `epic:workspace-dashboard/keymap` lets the
  engineer bind them.
- State that extensions contribute beside each environment's tmux session: `epic:workspace-dashboard/contributions`.

## Depends on

- `epic:parallel-workspaces/workspace-configuration`
- `epic:parallel-workspaces/repository-catalog`
- `epic:parallel-workspaces/coordinated-git`
- `epic:running-environments/provider-tmux`

Environment rows integrate `epic:parallel-workspaces/environment-lifecycle`. These are capability-level integrations: a
repository overview can be delivered before every lifecycle capability is finished.
