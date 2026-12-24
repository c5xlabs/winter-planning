# Delivered

The record of the destinations Winter Workspace has reached, newest first, each with the epics that carried it there. It
is a record of what people can now do, not a status board.

## Replace the Python Workspace tool (milestone:rust-workspace-parity)

An engineer can install Winter Workspace with `winter install` and use it in place of the Python tool, knowing what
works as before and which commands, options, and platforms differ.

| Epic                                   | Notes                                                                                       |
| -------------------------------------- | ------------------------------------------------------------------------------------------- |
| `epic:rust-adoption/workspace-release` | Workspace 0.1.0 published from its own repository and run through `winter workspace` (#841) |

## Use my tools from the dashboard (milestone:dashboard-plugins)

An engineer can open the selected worktree in their editor, compare a whole environment, and see which merge request
needs attention beside the Git changes. They can open that request directly from its worktree. Plugin authors can supply
those tools without rebuilding Winter.

| Epic                                     | Notes                                                                                                        |
| ---------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| `epic:workspace-dashboard/actions`       | Personal, workspace, and extension shortcuts run on the focused worktree or whole environment (#816)         |
| `epic:workspace-dashboard/contributions` | Plugin observations in worktree cells and environment headers, with an action bound to the shown item (#825) |

## Work from a terminal dashboard (milestone:terminal-dashboard)

An engineer keeps a live view of every environment and repository open beside their agents, sees what changed and what
failed without rerunning commands, and acts from it with the same safety the command line gives. No automation needs the
dashboard.

| Epic                                  | Notes                                                                                                            |
| ------------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| `epic:workspace-dashboard/overview`   | `winter dashboard`: live environments, worktrees, and standalones, per-repo detail, failure history (#756)       |
| `epic:workspace-dashboard/keymap`     | `[keybindings]`: named actions on your own keys and sequences, a bad binding explained, quit always works (#773) |
| `epic:workspace-dashboard/agent-view` | Effective agent model and effort with their sources and drift, reconciled by `ws init` in place (#780)           |

## Understand the workspace before acting (milestone:operate-with-confidence)

Engineers and agents can diagnose their workspace, inspect context dependencies, and find artifacts before acting,
without a check quietly repairing what it inspects.

| Epic                                               | Notes                                                                                                         |
| -------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| `epic:agent-ready-operation/dependency-graph`      | `winter graph`: every installed extension module and its declared dependencies, the picture lint reads (#702) |
| `epic:agent-ready-operation/workspace-diagnostics` | `winter doctor`: each check's source, status, and remediation, repairing nothing (#706)                       |
| `epic:agent-ready-operation/context-quality`       | `winter lint`: guidance and declarations checked by scope or change, exemptions counted and shown (#716)      |
| `epic:agent-ready-operation/artifact-space`        | `winter space`: one configurable directory for each kind of generated work, created by its caller (#727)      |

## Bring the team's harnesses and extensions (milestone:agent-ready-workspace)

An engineer installs the team's context and executable extensions, chooses the harness and models they use, and gives
agents the same managed skills and instructions without overwriting personal work.

| Epic                                                | Notes                                                                                                     |
| --------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| `epic:agent-ready-operation/extension-declarations` | One answer to which repositories are extensions and what each declares, without running their code (#559) |
| `epic:agent-ready-operation/executable-extensions`  | Extension hooks and checks run at their declared points, each failure saying how it failed (#563)         |
| `epic:agent-ready-operation/extension-management`   | Reconcile the declared extension set, reporting the exclude rules and context rows it changed (#560)      |
| `epic:agent-ready-operation/agent-model-resolution` | `winter agents`: each harness's resolved model, effort, and winning source before installing (#561)       |
| `epic:agent-ready-operation/harness-projection`     | Skills and agents projected into each harness without overwriting local work, drift inspectable (#562)    |

## Run the system in each environment (milestone:running-environments)

An engineer can provision a feature environment and run its declared services with tmux, Docker Compose, or
process-compose while another environment remains running. Failures identify the affected scope and preserve unrelated
resources.

| Epic                                                 | Notes                                                                                                          |
| ---------------------------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| `epic:running-environments/service-orchestration`    | One provider contract: consistent selection, partial starts and stops, attributable status, fair logs (#411)   |
| `epic:running-environments/resource-provisioning`    | `winter provision`: apply, reset, destroy, and clean declared targets, with a preview of their reach (#431)    |
| `epic:running-environments/provider-tmux`            | Native tmux provider with interactive access, logs, and recovery confined to its scope (#446)                  |
| `epic:running-environments/provider-docker`          | Native Docker Compose provider with precise targeting, trustworthy health, and kept volumes (#467)             |
| `epic:running-environments/provider-process-compose` | One isolated process-compose instance per scope, unchanged processes kept on `up`, stale ones recovered (#480) |

## Work across isolated branches (milestone:parallel-branches)

An engineer can put two agents in separate feature environments, move and inspect work across repositories, and include
nested workspaces deliberately. Branch operations protect local work and explain any partial completion.

| Epic                                             | Notes                                                                                                        |
| ------------------------------------------------ | ------------------------------------------------------------------------------------------------------------ |
| `epic:parallel-workspaces/environment-lifecycle` | Create, reconcile, inspect, and retire environment worktrees with visible safety checks (#269)               |
| `epic:parallel-workspaces/coordinated-git`       | Connect, fetch, integrate, diff, and push a repository set, each worktree keeping its own tracking (#285)    |
| `epic:parallel-workspaces/safe-history`          | Deliberate adopt, reset, and clean with preflight, approval, and the commits each move left behind (#301)    |
| `epic:parallel-workspaces/stacked-history`       | Declared stacks whose dependants move onto updated predecessors, resumable after a conflict (#309)           |
| `epic:parallel-workspaces/nested-workspaces`     | Nested workspaces initialized, inspected, and retired with verified identity and recursive protection (#316) |
| `epic:running-environments/scope-environment`    | `winter env`: a scope's runtime values resolved and inspected, shared by launching and observing (#331)      |

## Declare a workspace without forking Winter (milestone:declare-workspace)

An engineer can create and inspect a workspace, declare its repositories and local settings, and give an agent guidance
that matches the selected tool. They do not clone Winter's framework source to start configuring their own system.

| Epic                                               | Notes                                                                                                        |
| -------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| `epic:parallel-workspaces/component-runtime`       | The Rust Workspace component, invoked directly or through `winter workspace`, with consistent results        |
| `epic:rust-adoption/parity-validation`             | Recorded reference scenarios that replay the replacement against the Python tool                             |
| `epic:parallel-workspaces/workspace-configuration` | Workspace discovery and shared and local settings read as the reference does, invalid ones refused           |
| `epic:parallel-workspaces/repository-catalog`      | Listing and editing the declared repository inventory, apart from its checkouts (#196)                       |
| `epic:parallel-workspaces/reproducible-inputs`     | Standalone refs resolved, updated, frozen, and fingerprinted without changing working state (#213)           |
| `epic:agent-ready-operation/context-navigation`    | Topic guidance from the component, with the safety rules reaching the agent first (#236)                     |
| `epic:parallel-workspaces/workspace-bootstrap`     | `init`, `ws init`, and `ws prune`: create a workspace, reconcile its checkouts, remove stale material (#245) |
