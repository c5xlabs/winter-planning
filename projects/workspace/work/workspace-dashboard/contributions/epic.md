---
epic: workspace-dashboard/contributions
refinement: outline
status: planned
---

# Let extensions add to the dashboard

Part of `initiative:workspace-dashboard`; product requirements live in [requirements.md](./requirements.md).

## The problem

An extension author whose extension adds services, checks, or workflows wants engineers to see its state and act on it
from the dashboard, the way the Python tool's plugins once did. Those plugins ran as imported Python inside the tool, so
one broken plugin could take the dashboard down or pass off its badge as Workspace's own status. Workspace no longer
imports extension code, and until it offers another way in, every extension is invisible in the view.

## The outcome

An extension author contributes environment and worktree badges, named detail panels, and keybound actions from a
program in whatever language they choose. The dashboard shows each contribution as the extension's own, keeps it apart
from native observations, and carries on when a contribution fails. A legacy contribution the dashboard does not support
is named, with guidance on what replaces it.

## Depends on

- `epic:workspace-dashboard/overview`
- `epic:workspace-dashboard/keymap`
- `epic:workspace-dashboard/agent-view`
- `epic:agent-ready-operation/executable-extensions`
