# Milestones

Where Winter Workspace is headed, as destinations in the work of the people it serves, in the order they are meant to be
reached. Each milestone names the epics needed to reach it; each epic's own status is the truth, so this is a plan, not
a status board. Once a milestone is reached, it moves to the [delivered ledger](./delivered.md).

The milestones are useful destinations across the five initiatives, reached one after another. Each epic is listed once,
under the first milestone that needs it: a milestone is reached when its own epics are delivered, and each later
milestone builds on everything reached before it.

## Work from a terminal dashboard (milestone:terminal-dashboard)

An engineer keeps a live view of every environment and repository open beside their agents, sees what changed and what
failed without rerunning commands, and acts from it with the same safety the command line gives. No automation needs the
dashboard.

| Epic                                  | Status      |
| ------------------------------------- | ----------- |
| `epic:workspace-dashboard/overview`   | in-progress |
| `epic:workspace-dashboard/keymap`     | in-progress |
| `epic:workspace-dashboard/agent-view` | in-progress |

## Replace the Python Workspace tool (milestone:rust-workspace-parity)

An existing user can install and adopt the Rust Workspace component with the inventoried capabilities accounted for,
deliberate differences documented, and no supported first-party Python runtime path. Unresolved redesigns remain
blockers rather than being treated as implicit permission to drop functionality.

| Epic                                     | Status  |
| ---------------------------------------- | ------- |
| `epic:rust-adoption/workspace-migration` | planned |
| `epic:rust-adoption/workspace-release`   | planned |

## Future state

Ideas for where Workspace goes next, not yet needed by any milestone.

| Epic                                     | Status  |
| ---------------------------------------- | ------- |
| `epic:workspace-dashboard/contributions` | planned |
