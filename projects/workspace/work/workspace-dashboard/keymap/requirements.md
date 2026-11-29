# Dashboard keymap requirements

For `epic:workspace-dashboard/keymap`.

## Navigate with a recoverable keymap (product:dashboard-keyboard-control)

An engineer can adapt the dashboard's keys to their own habits without a broken binding locking them out.

Acceptance:

- Stable named actions can be remapped using ordinary keys, modifiers, leader keys, and timed multi-key sequences.
- Invalid bindings, unknown action names, and overlapping action conflicts are explained without discarding unrelated
  bindings, and an unconditional quit escape remains available despite a broken keymap.
- The error history's keys and the agent view's back key are fixed and are not among the remappable actions.
