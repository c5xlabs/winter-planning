---
epic: workspace-dashboard/actions
refinement: final
status: delivered
external: github:paul-gross/winter#816
---

# Run a plugin action on the current selection

Part of `initiative:workspace-dashboard`; product requirements live in [requirements.md](./requirements.md).

## The problem

An engineer has already found the right checkout in the dashboard. To review it in their editor they have to find it
again, and to compare the whole environment they have to collect the other worktrees too. Their old Python shortcuts
disappeared when Workspace stopped importing plugins.

## The outcome

The engineer presses `o` to open the selected checkout in Neovim or `D` to review all uncommitted changes in that
environment together. The plugin author can keep their editor integration in Python or choose another language.

## Depends on

- `epic:workspace-dashboard/overview`
- `epic:workspace-dashboard/keymap`
- `epic:workspace-dashboard/agent-view`
- `epic:agent-ready-operation/executable-extensions`
