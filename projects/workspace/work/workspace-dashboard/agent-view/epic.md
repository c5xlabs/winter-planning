---
epic: workspace-dashboard/agent-view
refinement: final
status: in-progress
external: github:paul-gross/winter#780
---

# See which agent settings are in effect, and bring copies up to date

Part of `initiative:workspace-dashboard`; product requirements live in [requirements.md](./requirements.md).

## The problem

When an agent runs on the wrong model or at the wrong effort, the engineer has to work out which default, override, or
generated copy won, and whether the copy on disk still matches what the workspace declares. Answering that from the
command line means several queries while the overview they were using is out of sight. Once they find a stale copy,
fixing it means leaving the dashboard to reconcile the workspace, then coming back to check that it worked.

## The outcome

From the dashboard, the engineer sees each agent's effective model and effort, where each value came from, which
overrides matched nothing, and whether generated copies have drifted from their declarations. The view agrees with the
non-interactive agent inspection, so what they see is what an agent gets. When a copy is stale or missing, they
reconcile the workspace from the same view, and see the real outcome once the run finishes. Opening the view, pressing
the key again, or quitting never starts a second run or reports an unfinished one as done.

## Depends on

- `epic:workspace-dashboard/overview`
- `epic:agent-ready-operation/agent-model-resolution`
- `epic:agent-ready-operation/harness-projection`
- `epic:parallel-workspaces/workspace-bootstrap`
- `epic:agent-ready-operation/executable-extensions`
