# Dashboard action requirements

For `epic:workspace-dashboard/actions`.

## Use personal and shared shortcuts (product:plugin-shortcuts)

An engineer can carry [personal shortcuts](../../../work/workspace-dashboard/presentations/author.md) between workspaces
in their dotfiles and use them alongside workspace and extension shortcuts under
`decision:workspace-dashboard/plugin-sources`.

Acceptance:

- A personal action works in two workspaces without edits to either. A workspace action appears only in that workspace.
- The engineer can identify which plugin supplies a shortcut and where it came from. A name collision cannot silently
  substitute a different program.
- Opening a newly cloned workspace cannot by itself start its plugins. The engineer can enable a source for that
  workspace and see which plugins are disabled before any of their observations run.

## Run the intended action (product:selection-actions)

An engineer can bind a plugin action by name and invoke it on the current selection. The
[Neovim example](../../../work/workspace-dashboard/presentations/review.md) shows one shortcut that follows focus and
another that spans repositories.

Acceptance:

- An action can target the workspace, an environment, a worktree or a standalone repository. `o` opens the focused
  worktree or standalone repository, including from detail. An absent worktree cannot launch an editor.
- From a worktree, the author can identify its workspace, main branch, repository and environment and list the other
  worktrees in that environment. An environment action has the same complete list.
- The dashboard shows applicable shortcuts and honours rebindings. Two plugin actions conflict on a key only where their
  areas overlap. A conflict names the actions and leaves navigation available.
- A program written in the author's language can run without taking the terminal or explicitly borrow it. On return,
  including after failure, the dashboard is usable at the same selection if it still exists.
- Refresh never invokes an action. A failed action identifies the plugin and leaves unrelated actions available.
- A sequence such as `yp` can copy the selected path without moving focus. The operator sees which shortcuts can
  complete a prefix and whether the requested action succeeded, without exposing the copied value.

## Understand an older plugin (product:plugin-migration)

An engineer moving from the Python tool can tell which parts of a plugin need replacing under
`decision:workspace-dashboard/contributions/contribution-replacement`.

Acceptance:

- The dashboard names unsupported plugins and bindings and points to migration guidance without importing the plugin.
- An older dashboard names unsupported contributions without disabling unrelated shortcuts from the same plugin. A
  shortcut that needs an unavailable contribution cannot run, under `decision:workspace-dashboard/plugin-rollout`.
- Guidance covers action callbacks, decorators, detail panels, Click commands and custom Textual screens separately. It
  distinguishes a dashboard shortcut from a CLI command and explains which legacy views have no in-dashboard replacement
  under `decision:workspace-dashboard/custom-screens`.
