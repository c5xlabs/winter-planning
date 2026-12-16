---
epic: workspace-dashboard/contributions
refinement: final
status: in-progress
external: github:paul-gross/winter#825
---

# Enrich worktree cells and environment headers

Part of `initiative:workspace-dashboard`; product requirements live in [requirements.md](./requirements.md).

## The problem

An engineer comparing branches can see which worktrees are dirty, but a clean worktree can still have a failed pipeline.
Looking up each branch in GitLab breaks the comparison and makes it easy to open the wrong merge request.

## The outcome

An engineer sees a merge request number, approval and pipeline result together in the worktree cell. They can open the
displayed request with a plugin action. Information about a whole environment appears once in its header. The dashboard
identifies the source and keeps Git and service status readable even when a plugin fails.

## Depends on

- `epic:workspace-dashboard/overview`
- `epic:workspace-dashboard/actions`
- `epic:agent-ready-operation/executable-extensions`
