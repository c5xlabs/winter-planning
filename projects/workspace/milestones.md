# Milestones

Where Winter Workspace is headed, as destinations in the work of the people it serves, in the order they are meant to be
reached. Each milestone names the epics needed to reach it; each epic's own status is the truth, so this is a plan, not
a status board. Once a milestone is reached, it moves to the [delivered ledger](./delivered.md).

The milestones are useful destinations across the five initiatives, reached one after another. Each epic is listed once,
under the first milestone that needs it: a milestone is reached when its own epics are delivered, and each later
milestone builds on everything reached before it.

## Work across isolated branches (milestone:parallel-branches)

An engineer can put two agents in separate feature environments, move and inspect work across repositories, and include
nested workspaces deliberately. Branch operations protect local work and explain any partial completion.

| Epic                                             | Status      |
| ------------------------------------------------ | ----------- |
| `epic:parallel-workspaces/environment-lifecycle` | in-progress |
| `epic:parallel-workspaces/coordinated-git`       | in-progress |
| `epic:parallel-workspaces/safe-history`          | in-progress |
| `epic:parallel-workspaces/stacked-history`       | in-progress |
| `epic:parallel-workspaces/nested-workspaces`     | in-progress |
| `epic:running-environments/scope-environment`    | in-progress |

## Run the system in each environment (milestone:running-environments)

An engineer can provision a feature environment and run its declared services with tmux, Docker Compose, or
process-compose while another environment remains running. Failures identify the affected scope and preserve unrelated
resources.

| Epic                                                 | Status  |
| ---------------------------------------------------- | ------- |
| `epic:running-environments/resource-provisioning`    | planned |
| `epic:running-environments/service-orchestration`    | planned |
| `epic:running-environments/provider-tmux`            | planned |
| `epic:running-environments/provider-docker`          | planned |
| `epic:running-environments/provider-process-compose` | planned |
| `epic:agent-ready-operation/executable-extensions`   | planned |

## Bring the team's harnesses and extensions (milestone:agent-ready-workspace)

An engineer installs the team's context and executable extensions, chooses the harness and models they use, and gives
agents the same managed skills and instructions without overwriting personal work.

| Epic                                                | Status  |
| --------------------------------------------------- | ------- |
| `epic:agent-ready-operation/extension-management`   | planned |
| `epic:agent-ready-operation/agent-model-resolution` | planned |
| `epic:agent-ready-operation/harness-projection`     | planned |

## Understand the workspace before acting (milestone:operate-with-confidence)

Engineers and agents can diagnose their workspace, inspect context dependencies, and find artifacts before acting,
without a check quietly repairing what it inspects.

| Epic                                               | Status  |
| -------------------------------------------------- | ------- |
| `epic:agent-ready-operation/dependency-graph`      | planned |
| `epic:agent-ready-operation/workspace-diagnostics` | planned |
| `epic:agent-ready-operation/context-quality`       | planned |
| `epic:agent-ready-operation/artifact-space`        | planned |

## Work from a terminal dashboard (milestone:terminal-dashboard)

An engineer keeps a live view of every environment and repository open beside their agents, sees what changed and what
failed without rerunning commands, and acts from it with the same safety the command line gives. No automation needs the
dashboard.

| Epic                                  | Status  |
| ------------------------------------- | ------- |
| `epic:workspace-dashboard/overview`   | planned |
| `epic:workspace-dashboard/keymap`     | planned |
| `epic:workspace-dashboard/agent-view` | planned |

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
