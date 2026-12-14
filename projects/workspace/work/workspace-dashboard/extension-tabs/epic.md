---
epic: workspace-dashboard/extension-tabs
refinement: outline
status: planned
---

# Give an extension its own dashboard tab

Part of `initiative:workspace-dashboard`. See the [research on plugin binaries](./research/plugin-binaries/research.md).

## The problem

An engineer working through a queue of pull requests needs to filter the list, inspect a change, and check its worktree
without losing their place. The badges, actions, and detail panels planned in `epic:workspace-dashboard/contributions`
add to existing views. They give the extension author nowhere to put the queue itself, so the engineer has to switch
tools.

## The outcome

An extension author can ship and update a full interactive tab from their own repository without rebuilding Winter. The
engineer can move between that tab and Winter's own tabs, then return to the same filtered list and selection. If the
extension stops responding, the rest of the dashboard stays usable.
