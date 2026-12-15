---
initiative: workspace-dashboard
refinement: outline
epics:
  - overview
  - keymap
  - agent-view
  - actions
  - contributions
---

# Work from a terminal dashboard

Engineers running several environments at once need one live view of the workspace that they can trust and act from.

## The problem

An engineer comparing work across environments has to remember which checkout is dirty, which remote each worktree
tracks, and which service or agent configuration explains a failure. Repeated terminal queries lose that context. A
dashboard that goes blank, presents stale state as current, or acts on a selection that has since changed makes the
shortcut more dangerous than the commands it replaces.

## The outcome

`epic:workspace-dashboard/overview` gives the engineer a live overview of environments, worktrees, and standalone
repositories, a detail view of the repository under the cursor, and a session history of failures they can inspect
without rerunning anything. `epic:workspace-dashboard/keymap` lets them bind the dashboard's named actions to their own
keys and sequences without a broken binding locking them out.

`epic:workspace-dashboard/agent-view` shows the resolved agent model and effort, where each value came from, and whether
generated copies still match their declarations. When they don't, the engineer reconciles the workspace from the same
view, with the same safety the command line gives.

`epic:workspace-dashboard/actions` lets an engineer use their own shortcuts on the current selection, from opening one
worktree in an editor to comparing every repository in its environment. `epic:workspace-dashboard/contributions` lets a
plugin add information to worktree cells and environment headers. An engineer can see a failed pipeline beside the merge
request number and open that very request with a key. See [a review from the dashboard](./presentations/review.md) and
[the plugin author's side](./presentations/author.md).

## Left for later

The observations belong to their owners: repository and environment state to `initiative:parallel-workspaces`, service
state to `epic:running-environments/service-orchestration` and its providers, and agent settings to
`initiative:agent-ready-operation`. This initiative presents those observations and starts their operations without
redefining what they mean. `epic:agent-ready-operation/executable-extensions` supplies the external process boundary
contributed programs run through.

## Stance

The dashboard is a view over the observations and operations the command line already offers. It is never a second
source of truth or a second set of safety rules, and no automation requires it. On open or refresh, Winter reads
workspace state and invokes only observers, whose authors must keep them read-only. A missing or failed observation is
shown as missing or failed, never as clean or stopped, and one failing contribution or refresh never blanks the rest of
the view. Under `decision:workspace-dashboard/contribution-scope`, the parity build loads no extension code. The plugin
epics use external programs under `decision:workspace-dashboard/contributions/contribution-replacement`. Winter
identifies the owner of each contribution and keeps it distinct from its own observations and actions.
