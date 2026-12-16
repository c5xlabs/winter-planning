# Milestones

Where Winter Workspace is headed, as destinations in the work of the people it serves, in the order they are meant to be
reached. Each milestone names the epics needed to reach it; each epic's own status is the truth, so this is a plan, not
a status board. Once a milestone is reached, it moves to the [delivered ledger](./delivered.md).

The milestones are useful destinations across the five initiatives, reached one after another. Each epic is listed once,
under the first milestone that needs it: a milestone is reached when its own epics are delivered, and each later
milestone builds on everything reached before it.

## Replace the Python Workspace tool (milestone:rust-workspace-parity)

An engineer can install Rust Workspace and switch from the Python tool knowing which capabilities work as before and
which changed. Before declaring the replacement complete, the product owner reviews the evidence from the capability
epics once against the inventory. Missing capabilities and unapproved differences block this milestone, not publication
of a Workspace release.

| Epic                                   | Status      |
| -------------------------------------- | ----------- |
| `epic:rust-adoption/workspace-release` | in-progress |

## Use my tools from the dashboard (milestone:dashboard-plugins)

An engineer can open the selected worktree in their editor, compare a whole environment, and see which merge request
needs attention beside the Git changes. They can open that request directly from its worktree. Plugin authors can supply
those tools without rebuilding Winter.

| Epic                                     | Status      |
| ---------------------------------------- | ----------- |
| `epic:workspace-dashboard/actions`       | delivered   |
| `epic:workspace-dashboard/contributions` | in-progress |
